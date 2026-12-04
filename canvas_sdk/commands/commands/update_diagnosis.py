from typing import Any, ClassVar

from pydantic import Field
from pydantic_core import InitErrorDetails

from canvas_sdk.commands.base import _BaseCommand as BaseCommand
from canvas_sdk.commands.commands.assess import AssessCommand, category_domain_errors
from canvas_sdk.commands.constants import ApproximateDate, CategoryDomain

_TEXT_MAX_LENGTH = 2048


class UpdateDiagnosisCommand(BaseCommand):
    """A class for managing an Update Diagnosis command within a specific note.

    When `new_condition_code` is a code the patient already has on the chart, committing assesses
    that condition instead of recording a new one, and `approximate_date_of_onset`,
    `show_in_problem_list`, `category_domain` and `status` apply to it as they do on an Assess.
    Leaving them out keeps the charted condition's onset, problem list status and domain, and
    `category_domain` can set a domain but not clear one. Canvas refuses them with a code not on
    the chart, since the card shows them only for a charted condition, and the new condition keeps
    the changed one's categories; an edit to such a code clears them. A `category_domain` with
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
        return errors


__exports__ = ("UpdateDiagnosisCommand",)
