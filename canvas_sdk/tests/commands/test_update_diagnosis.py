import datetime
import json
from typing import Any

import pytest
from pydantic_core import ValidationError

from canvas_sdk.commands import AssessCommand
from canvas_sdk.commands.commands.update_diagnosis import UpdateDiagnosisCommand
from canvas_sdk.commands.constants import CategoryDomain

NOTE_UUID = "9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d"
COMMAND_UUID = "1b9d6bcd-bbfd-4b2d-9b5d-ab8dfbbd4bed"
MAX_LENGTH = 2048


def _field(name: str, value: Any) -> dict[str, Any]:
    """Keyword arguments setting one field, typed loosely so a test can send any value."""
    return {name: value}


# --- background and narrative max length ----------------------------------
#
# Checked when an effect is built rather than when the field is set. On the field it raised at the
# assigning line, which breaks a plugin assembling this text part-way through a handler. Deferring
# keeps the over-long value off the chart without crashing the handler that produced it.


@pytest.mark.parametrize("field", ["background", "narrative"])
def test_accepts_max_length(field: str) -> None:
    """The boundary belongs on the allowed side, and the value is not rewritten."""
    text = "a" * MAX_LENGTH

    command = UpdateDiagnosisCommand(note_uuid=NOTE_UUID, **_field(field, text))

    assert getattr(command, field) == text
    assert command.originate()


@pytest.mark.parametrize("field", ["background", "narrative"])
def test_over_long_text_can_be_set_without_raising(field: str) -> None:
    """The regression this shape exists to prevent: assignment stays quiet."""
    text = "a" * (MAX_LENGTH + 500)
    command = UpdateDiagnosisCommand(note_uuid=NOTE_UUID)

    setattr(command, field, text)

    assert getattr(command, field) == text


@pytest.mark.parametrize("field", ["background", "narrative"])
def test_over_long_text_is_refused_when_the_effect_is_built(field: str) -> None:
    """Refused at the boundary instead, so it never reaches the chart."""
    command = UpdateDiagnosisCommand(note_uuid=NOTE_UUID, **_field(field, "a" * (MAX_LENGTH + 1)))

    with pytest.raises(ValidationError) as caught:
        command.originate()

    assert f"{field} cannot be longer than {MAX_LENGTH} characters" in str(caught.value)


@pytest.mark.parametrize("field", ["background", "narrative"])
def test_over_long_text_is_refused_on_an_edit_too(field: str) -> None:
    """An edit carries the data as well, so the same limit applies."""
    command = UpdateDiagnosisCommand(
        command_uuid=COMMAND_UUID, **_field(field, "a" * (MAX_LENGTH + 1))
    )

    with pytest.raises(ValidationError):
        command.edit()


def test_both_fields_are_reported_together() -> None:
    """Deferring to the effect means a caller is told about every value at once."""
    command = UpdateDiagnosisCommand(
        note_uuid=NOTE_UUID,
        background="a" * (MAX_LENGTH + 1),
        narrative="a" * (MAX_LENGTH + 1),
    )

    with pytest.raises(ValidationError) as caught:
        command.originate()

    assert len(caught.value.errors()) == 2


@pytest.mark.parametrize("field", ["background", "narrative"])
def test_defaults_to_none(field: str) -> None:
    """Both fields are optional and default to None."""
    assert getattr(UpdateDiagnosisCommand(note_uuid=NOTE_UUID), field) is None


# --- the Assess fields for a charted new code -------------------------------
#
# A new code the patient already has assesses that condition, so the command takes Assess's fields.


def _payload_data(command: UpdateDiagnosisCommand) -> dict:
    """The data an originate effect sends."""
    return json.loads(command.originate().payload)["data"]


def test_originate_sends_the_assess_fields() -> None:
    """Each field is sent under its own name, enums as their values and the onset as a date."""
    data = _payload_data(
        UpdateDiagnosisCommand(
            note_uuid=NOTE_UUID,
            new_condition_code="E119",
            approximate_date_of_onset=datetime.date(2020, 5, 1),
            show_in_problem_list=True,
            category_domain=CategoryDomain.FUNCTIONAL_STATUS,
            status=UpdateDiagnosisCommand.Status.STABLE,
        )
    )

    assert data["approximate_date_of_onset"] == "2020-05-01"
    assert data["show_in_problem_list"] is True
    assert data["category_domain"] == "functional-status"
    assert data["status"] == "stable"


def test_originate_omits_the_assess_fields_when_unset() -> None:
    """Left out, none is sent, so the charted condition keeps its onset, box and domain."""
    data = _payload_data(UpdateDiagnosisCommand(note_uuid=NOTE_UUID, new_condition_code="E119"))

    for name in ("approximate_date_of_onset", "show_in_problem_list", "category_domain", "status"):
        assert name not in data


def test_edit_sends_the_assess_fields() -> None:
    """An edit carries the fields too."""
    effect = UpdateDiagnosisCommand(
        command_uuid=COMMAND_UUID,
        show_in_problem_list=False,
        status=UpdateDiagnosisCommand.Status.IMPROVED,
    ).edit()

    data = json.loads(effect.payload)["data"]
    assert data["show_in_problem_list"] is False
    assert data["status"] == "improved"


def test_status_is_assess_status() -> None:
    """One set of status values for both commands."""
    assert UpdateDiagnosisCommand.Status is AssessCommand.Status


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("status", "better"),
        ("category_domain", "housing"),
        ("approximate_date_of_onset", "13/2020"),
    ],
)
def test_rejects_values_canvas_does_not_record(field: str, value: str) -> None:
    """Only the values the card offers are accepted."""
    with pytest.raises(ValidationError):
        UpdateDiagnosisCommand(note_uuid=NOTE_UUID, **_field(field, value))


def test_domain_with_problem_list_off_is_refused() -> None:
    """An encounter diagnosis has no domain, as on the card."""
    command = UpdateDiagnosisCommand(
        note_uuid=NOTE_UUID, show_in_problem_list=False, category_domain=CategoryDomain.SDOH
    )

    with pytest.raises(ValidationError, match="cannot be sent with show_in_problem_list=False"):
        command.originate()
