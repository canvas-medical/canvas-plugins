from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import Field
from pydantic_core import InitErrorDetails

from canvas_sdk.commands.base import _BaseCommand
from canvas_sdk.commands.constants import ApproximateDate, CategoryDomain
from canvas_sdk.v1.data import Condition

CONDITION_VALIDATED_METHODS = frozenset({"originate", "edit"})


def category_domain_errors(command: _BaseCommand, method: str) -> list[InitErrorDetails]:
    """Refuse a domain sent for an encounter diagnosis, as the command card does.

    This sees the fields set on the same command object. A domain sent on its own to a command
    whose stored box is off passes here, and the commit refuses it, leaving the command staged.
    """
    domain = getattr(command, "category_domain", None)
    box_off = getattr(command, "show_in_problem_list", None) is False
    if method not in CONDITION_VALIDATED_METHODS or not (domain and box_off):
        return []
    message = "category_domain cannot be sent with show_in_problem_list=False"
    return [command._create_error_detail("value", message, domain)]


class AssessCommand(_BaseCommand):
    """A class for managing an Assess command within a specific note.

    Name the condition either by `condition_id`, for a condition already on the patient's chart,
    or by `icd10_code`, which reuses the patient's charted condition with that code or records a
    new one on the problem list.

    `show_in_problem_list` records the condition as a problem list item (True) or an encounter
    diagnosis (False) when the command is committed. Leaving it out keeps the condition's current
    status, and a new condition defaults to the problem list.

    `category_domain` records the domain (SDOH, functional, disability or cognitive status) a
    problem list item belongs to. Leaving it out, or sending None, keeps the command's domain, so
    a plugin can set a domain but not clear one. It cannot be sent with
    `show_in_problem_list=False`, since an encounter diagnosis has no domain; the commit also
    refuses a domain left stored with the box off.
    """

    class Meta:
        key = "assess"

    class Status(Enum):
        IMPROVED = "improved"
        STABLE = "stable"
        DETERIORATED = "deteriorated"

    condition_id: UUID | str | None = Field(
        default=None, json_schema_extra={"commands_api_name": "condition"}
    )
    icd10_code: str | None = None
    approximate_date_of_onset: ApproximateDate | None = None
    show_in_problem_list: bool | None = None
    category_domain: CategoryDomain | None = None
    background: str | None = None
    status: Status | None = None
    narrative: str | None = Field(default=None, max_length=2048)

    def _get_error_details(self, method: Any) -> list[InitErrorDetails]:
        errors = super()._get_error_details(method)
        errors.extend(category_domain_errors(self, method))

        if method not in CONDITION_VALIDATED_METHODS:
            return errors

        # Both keys name the condition, so sending both (even one empty) would let one overwrite
        # the other.
        if self.is_dirty("condition_id") and self.is_dirty("icd10_code"):
            errors.append(
                self._create_error_detail(
                    "value",
                    "Name the condition with either condition_id or icd10_code, not both",
                    self.icd10_code,
                )
            )
            return errors

        if not self.condition_id:
            return errors

        condition_patient_id = (
            Condition.objects.filter(id=self.condition_id)
            .values_list("patient__id", flat=True)
            .first()
        )

        if condition_patient_id is None or not self._is_target_patient(condition_patient_id):
            errors.append(
                self._create_error_detail(
                    "value",
                    f"Condition {self.condition_id} does not belong to this command's patient",
                    self.condition_id,
                )
            )

        return errors


__exports__ = ("AssessCommand",)
