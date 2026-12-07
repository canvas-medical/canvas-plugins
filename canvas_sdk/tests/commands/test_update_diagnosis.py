import datetime
import json
from typing import Any

import pytest
from pydantic_core import ValidationError

from canvas_sdk.commands import AssessCommand
from canvas_sdk.commands.commands.update_diagnosis import UpdateDiagnosisCommand
from canvas_sdk.commands.constants import CategoryDomain, CodeSystems
from canvas_sdk.test_utils.factories import CommandFactory, ConditionFactory, NoteFactory
from canvas_sdk.v1.data import Note
from canvas_sdk.v1.data.condition import ConditionCoding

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


def test_originate_sends_the_assess_fields(db: None) -> None:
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


def test_edit_sends_the_assess_fields(db: None) -> None:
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


def test_domain_with_problem_list_off_is_refused(db: None) -> None:
    """An encounter diagnosis has no domain, as on the card."""
    command = UpdateDiagnosisCommand(
        note_uuid=NOTE_UUID, show_in_problem_list=False, category_domain=CategoryDomain.SDOH
    )

    with pytest.raises(ValidationError, match="cannot be sent with show_in_problem_list=False"):
        command.originate()


# --- the Assess fields need a code on the chart ------------------------------
#
# Checked when the effect is built, so the plugin gets the error in its handler instead of the
# whole Change Diagnosis being refused after the handler returns.

NOT_ON_CHART = "apply only when new_condition_code is on the patient's chart"


@pytest.fixture
def note(db: None) -> Note:
    """A note whose patient has E11.9 charted, stored with its dot as imports often do."""
    note = NoteFactory.create()
    condition = ConditionFactory.create(patient=note.patient)
    ConditionCoding.objects.create(
        condition=condition, system=CodeSystems.ICD10, code="E11.9", display="Diabetes"
    )
    return note


@pytest.mark.parametrize("code", ["E119", "e11.9", " E11.9 "])
def test_the_fields_are_accepted_for_a_charted_code(note: Note, code: str) -> None:
    """Any form of a charted code passes."""
    command = UpdateDiagnosisCommand(
        note_uuid=str(note.id), new_condition_code=code, status=UpdateDiagnosisCommand.Status.STABLE
    )

    assert command.originate()


@pytest.mark.parametrize("field", ["approximate_date_of_onset", "show_in_problem_list", "status"])
def test_a_field_with_a_code_not_on_the_chart_is_refused(note: Note, field: str) -> None:
    """Each field alone is enough, and the plugin is told which it sent."""
    value = {
        "approximate_date_of_onset": datetime.date(2020, 1, 1),
        "show_in_problem_list": False,
        "status": UpdateDiagnosisCommand.Status.STABLE,
    }[field]
    command = UpdateDiagnosisCommand(
        note_uuid=str(note.id), new_condition_code="L309", **_field(field, value)
    )

    with pytest.raises(ValidationError, match=f"{field} {NOT_ON_CHART}"):
        command.originate()


@pytest.mark.parametrize(
    "condition_kwargs",
    [{"deleted": True}, {"surgical": True}, {"committer": None}],
    ids=["deleted", "surgical", "uncommitted"],
)
def test_a_condition_that_isnt_charted_does_not_count(
    db: None, condition_kwargs: dict[str, Any]
) -> None:
    """Only charted conditions, as Canvas picks them."""
    note = NoteFactory.create()
    condition = ConditionFactory.create(patient=note.patient, **condition_kwargs)
    ConditionCoding.objects.create(condition=condition, system=CodeSystems.ICD10, code="L309")
    command = UpdateDiagnosisCommand(
        note_uuid=str(note.id), new_condition_code="L309", category_domain=CategoryDomain.SDOH
    )

    with pytest.raises(ValidationError, match=NOT_ON_CHART):
        command.originate()


def test_another_patients_charted_code_does_not_count(note: Note) -> None:
    """The code must be on this note's patient's chart."""
    command = UpdateDiagnosisCommand(
        note_uuid=str(NoteFactory.create().id),
        new_condition_code="E119",
        status=UpdateDiagnosisCommand.Status.STABLE,
    )

    with pytest.raises(ValidationError, match=NOT_ON_CHART):
        command.originate()


def test_no_fields_no_check(note: Note) -> None:
    """A code not on the chart records a new condition when no Assess field is sent."""
    assert UpdateDiagnosisCommand(note_uuid=str(note.id), new_condition_code="L309").originate()


def test_an_unknown_patient_is_left_to_canvas(db: None) -> None:
    """A note made by an earlier effect in the same handler doesn't exist yet."""
    command = UpdateDiagnosisCommand(
        note_uuid=NOTE_UUID, new_condition_code="L309", status=UpdateDiagnosisCommand.Status.STABLE
    )

    assert command.originate()


@pytest.mark.parametrize(
    ("pick", "refused"),
    [
        ({"value": 12, "extra": None, "text": "Diabetes"}, False),
        ({"value": "L309", "extra": {"coding": []}, "text": "Rash"}, True),
        (None, True),
    ],
    ids=["charted-pick", "code-pick", "no-pick"],
)
def test_an_edit_without_a_code_is_checked_against_the_stored_pick(
    note: Note, pick: dict[str, Any] | None, refused: bool
) -> None:
    """The stored pick is charted when it carries no `extra`, as on the card."""
    stored = CommandFactory.create(
        note=note, patient=note.patient, schema_key="updateDiagnosis", data={"new_condition": pick}
    )
    command = UpdateDiagnosisCommand(
        command_uuid=str(stored.id), status=UpdateDiagnosisCommand.Status.STABLE
    )

    if refused:
        with pytest.raises(ValidationError, match=NOT_ON_CHART):
            command.edit()
    else:
        assert command.edit()


def test_an_edit_sending_a_code_checks_that_code(note: Note) -> None:
    """A new code sent on the edit wins over the stored pick."""
    stored = CommandFactory.create(
        note=note,
        patient=note.patient,
        schema_key="updateDiagnosis",
        data={"new_condition": {"value": 12, "extra": None}},
    )
    command = UpdateDiagnosisCommand(
        command_uuid=str(stored.id),
        new_condition_code="L309",
        status=UpdateDiagnosisCommand.Status.STABLE,
    )

    with pytest.raises(ValidationError, match=NOT_ON_CHART):
        command.edit()
