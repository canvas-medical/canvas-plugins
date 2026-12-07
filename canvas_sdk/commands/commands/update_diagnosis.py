from typing import Any, ClassVar

from django.db.models import Value
from django.db.models.functions import Replace, Trim, Upper
from pydantic import Field
from pydantic_core import InitErrorDetails

from canvas_sdk.commands.base import _BaseCommand as BaseCommand
from canvas_sdk.commands.commands.assess import (
    CONDITION_VALIDATED_METHODS,
    AssessCommand,
    category_domain_errors,
)
from canvas_sdk.commands.constants import ApproximateDate, CategoryDomain, CodeSystems
from canvas_sdk.v1.data import Command
from canvas_sdk.v1.data.condition import ConditionCoding

_TEXT_MAX_LENGTH = 2048
_ASSESS_FIELDS = ("approximate_date_of_onset", "show_in_problem_list", "category_domain", "status")


def _is_charted(patient_id: str, icd10_code: str) -> bool:
    """Whether the patient has a charted condition with the ICD-10 code, ignoring dots and case.

    Charted means committed, not entered in error, not deleted and not surgical, as Canvas decides
    when it picks the condition for a Change Diagnosis.
    """
    return (
        ConditionCoding.objects.alias(
            normalized=Upper(Replace(Trim("code"), Value("."), Value("")))
        )
        .filter(
            system=CodeSystems.ICD10,
            normalized=icd10_code.strip(" ").replace(".", "").upper(),
            condition__patient__id=patient_id,
            condition__committer__isnull=False,
            condition__entered_in_error__isnull=True,
            condition__deleted=False,
            condition__surgical=False,
        )
        .exists()
    )


class UpdateDiagnosisCommand(BaseCommand):
    """A class for managing an Update Diagnosis command within a specific note.

    When `new_condition_code` is a code the patient already has on the chart, committing assesses
    that condition instead of recording a new one, and `approximate_date_of_onset`,
    `show_in_problem_list`, `category_domain` and `status` apply to it as they do on an Assess.
    Leaving them out keeps the charted condition's onset, problem list status and domain, and
    `category_domain` can set a domain but not clear one. With a code not on the chart they raise
    a ValidationError when the effect is built, since the card shows them only for a charted
    condition; an edit to such a code clears them. When the patient isn't known yet (a note
    created by an earlier effect in the same handler), Canvas refuses the whole effect after the
    handler returns, with no error back to the plugin, so the plugin should confirm the code is on
    the patient's chart before sending these fields. A `category_domain` with
    `show_in_problem_list=False` is refused here when both are sent together, and at commit when
    the stored pair has them.

    After the commit, `Command.assessed_condition` and `Command.assessment` return the condition
    and the assessment it landed on, on either path.
    """

    class Meta:
        key = "updateDiagnosis"

    Status: ClassVar[type[AssessCommand.Status]] = AssessCommand.Status

    condition_code: str | None = Field(
        default=None, json_schema_extra={"commands_api_name": "condition"}
    )
    new_condition_code: str | None = Field(
        default=None, json_schema_extra={"commands_api_name": "new_condition"}
    )
    approximate_date_of_onset: ApproximateDate | None = None
    show_in_problem_list: bool | None = None
    category_domain: CategoryDomain | None = None
    status: AssessCommand.Status | None = None
    background: str | None = None
    narrative: str | None = None

    def _get_error_details(self, method: Any) -> list[InitErrorDetails]:
        """Check the text fields against the length the record accepts, and the domain's box.

        Checked when an effect is built rather than declared on the fields: `validate_assignment` is
        on, so a bound on the field raises at the line that assigns it, part-way through a handler.
        A caller assembling this text from a longer source would crash where it is set instead of
        being told when the command is written.
        """
        errors = super()._get_error_details(method)

        for name in ("background", "narrative"):
            value = getattr(self, name)
            if value is not None and len(value) > _TEXT_MAX_LENGTH:
                errors.append(
                    self._create_error_detail(
                        "value",
                        f"{name} cannot be longer than {_TEXT_MAX_LENGTH} characters",
                        value,
                    )
                )

        errors.extend(category_domain_errors(self, method))
        errors.extend(self._assess_fields_errors(method))
        return errors

    def _assess_fields_errors(self, method: str) -> list[InitErrorDetails]:
        """Refuse the Assess fields for a new code the patient doesn't have on the chart."""
        if method not in CONDITION_VALIDATED_METHODS:
            return []
        sent = [name for name in _ASSESS_FIELDS if getattr(self, name) is not None]
        if not sent or (patient_id := self._anchor_patient_id()) is None:
            return []

        if self.new_condition_code:
            charted = _is_charted(patient_id, self.new_condition_code)
        elif self.command_uuid and method == "edit" and not self.is_dirty("new_condition_code"):
            # The stored pick is a charted condition when it carries no `extra`, as on the card.
            data = (
                Command.objects.filter(id=self.command_uuid).values_list("data", flat=True).first()
            )
            pick = (data or {}).get("new_condition")
            charted = (
                isinstance(pick, dict) and bool(pick.get("value")) and pick.get("extra") is None
            )
        else:
            charted = False

        if charted:
            return []
        message = f"{', '.join(sent)} apply only when new_condition_code is on the patient's chart"
        return [self._create_error_detail("value", message, self.new_condition_code)]


__exports__ = ("UpdateDiagnosisCommand",)
