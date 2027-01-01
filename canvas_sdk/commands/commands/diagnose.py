from pydantic import Field

from canvas_sdk.commands.base import _BaseCommand
from canvas_sdk.commands.constants import ApproximateDate


class DiagnoseCommand(_BaseCommand):
    """A class for managing a Diagnose command within a specific note.

    Deprecated: use AssessCommand(icd10_code=...), which diagnoses a new condition or reuses the
    one already on the patient's chart. On an instance that records Diagnose as Assess, this
    command is saved as an Assess, with no condition set when Canvas doesn't recognize the code.
    """

    class Meta:
        key = "diagnose"

    icd10_code: str | None = Field(
        default=None, json_schema_extra={"commands_api_name": "diagnose"}
    )
    background: str | None = None
    approximate_date_of_onset: ApproximateDate | None = None
    today_assessment: str | None = Field(default=None, max_length=2048)


__exports__ = ("DiagnoseCommand",)
