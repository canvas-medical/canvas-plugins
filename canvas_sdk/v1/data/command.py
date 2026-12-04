from django.apps import apps
from django.db import models

from canvas_sdk.v1.data.assessment import Assessment
from canvas_sdk.v1.data.base import IdentifiableModel, MetadataModel, Model, TimestampedModel
from canvas_sdk.v1.data.condition import Condition


class Command(TimestampedModel, IdentifiableModel):
    """Command."""

    class Meta:
        db_table = "canvas_sdk_data_commands_command_001"

    originator = models.ForeignKey(
        "v1.CanvasUser", on_delete=models.DO_NOTHING, null=True, related_name="commands_originated"
    )
    committer = models.ForeignKey(
        "v1.CanvasUser", on_delete=models.DO_NOTHING, null=True, related_name="commands_committed"
    )
    entered_in_error = models.ForeignKey(
        "v1.CanvasUser",
        on_delete=models.DO_NOTHING,
        null=True,
        related_name="commands_entered_in_error",
    )
    state = models.CharField(max_length=20)
    patient = models.ForeignKey("v1.Patient", on_delete=models.DO_NOTHING, null=True)
    note = models.ForeignKey("v1.Note", on_delete=models.DO_NOTHING, related_name="commands")
    schema_key = models.TextField()
    data = models.JSONField()
    custom_html = models.TextField(null=True)
    origination_source = models.CharField(max_length=20)
    anchor_object_type = models.CharField(max_length=100)
    anchor_object_dbid = models.BigIntegerField()
    edited_by = models.ManyToManyField(
        "v1.CanvasUser", related_name="commands_edited", through="v1.CommandEditedBy"
    )

    @property
    def anchor_object(self) -> models.Model | None:
        """
        Use the anchor_object_type and anchor_object_dbid to get the anchor object for the command.

        A Change Diagnosis (updateDiagnosis) committed to a condition already on the chart is
        anchored to a deleted placeholder, so this raises DoesNotExist for it; read
        `assessed_condition` and `assessment` instead.
        """
        # TODO: Is the anchor object type enough here, or do we need a mapping? The home-app model
        #  names might not exactly match the plugins model names.
        if not self.anchor_object_type or not self.anchor_object_dbid:
            return None

        anchor_model = apps.get_model(
            app_label=self._meta.app_label, model_name=self.anchor_object_type
        )
        return anchor_model.objects.get(dbid=self.anchor_object_dbid)

    @property
    def assessed_condition(self) -> Condition | None:
        """The condition a committed Change Diagnosis (`updateDiagnosis`) assessed, else None.

        The charted condition when the new code was one the patient has, otherwise the new
        condition the commit recorded. Still returned after the command is entered in error.
        """
        condition_dbid, _ = self._update_diagnosis_targets()
        return Condition.objects.filter(dbid=condition_dbid).first() if condition_dbid else None

    @property
    def assessment(self) -> Assessment | None:
        """The assessment a committed Change Diagnosis recorded on `assessed_condition`, else None.

        Still returned after the command is entered in error, with `entered_in_error` set.
        """
        condition_dbid, assessment_dbid = self._update_diagnosis_targets()
        if assessment_dbid:
            return Assessment.objects.filter(dbid=assessment_dbid).first()
        if not condition_dbid:
            return None
        return (
            Assessment.objects.filter(condition__dbid=condition_dbid, note__dbid=self.note_id)
            .order_by("dbid")
            .first()
        )

    def _update_diagnosis_targets(self) -> tuple[int | None, int | None]:
        """The dbids of the condition and assessment a settled Change Diagnosis landed on.

        A commit that assessed a condition already on the chart stores them in home-app as
        `data["charted_condition"] = {"condition_id": ..., "snapshot": {"assessment_id": ...}}`
        (home-app's tests pin that layout) and leaves its anchor a deleted placeholder; any other
        commit anchors to the new condition. Data in another shape reads as nothing assessed.
        """
        if self.schema_key != "updateDiagnosis" or self.state not in (
            "committed",
            "entered_in_error",
        ):
            return None, None
        charted = (self.data or {}).get("charted_condition")
        if charted is None:
            return self.anchor_object_dbid or None, None
        snapshot = charted.get("snapshot") if isinstance(charted, dict) else None
        condition_dbid = charted.get("condition_id") if isinstance(charted, dict) else None
        assessment_dbid = snapshot.get("assessment_id") if isinstance(snapshot, dict) else None
        if not isinstance(condition_dbid, int) or not isinstance(assessment_dbid, int):
            return None, None
        return condition_dbid, assessment_dbid


class CommandEditedBy(Model):
    """M2M for Command -> CanvasUsers who edited it."""

    class Meta:
        db_table = "canvas_sdk_data_commands_command_edited_by_001"

    command = models.ForeignKey(Command, on_delete=models.DO_NOTHING, related_name="+")
    user = models.ForeignKey("v1.CanvasUser", on_delete=models.DO_NOTHING, related_name="+")


class CommandMetadata(MetadataModel):
    """A class representing Command Metadata."""

    class Meta:
        db_table = "canvas_sdk_data_api_commandmetadata_001"

    command = models.ForeignKey("v1.Command", on_delete=models.CASCADE, related_name="metadata")


__exports__ = ("Command", "CommandEditedBy", "CommandMetadata")
