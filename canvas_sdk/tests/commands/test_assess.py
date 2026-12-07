import datetime
import json

import pytest
from pydantic_core import ValidationError

from canvas_sdk.commands import AssessCommand
from canvas_sdk.commands.constants import CategoryDomain
from canvas_sdk.test_utils.factories import NoteFactory, PatientFactory
from canvas_sdk.v1.data import Command, Condition, Note, Patient


@pytest.fixture
def patient(db: None) -> Patient:
    """A patient who owns the note the command is charted in."""
    return PatientFactory.create()


@pytest.fixture
def other_patient(db: None) -> Patient:
    """An unrelated patient, used to build a cross-patient condition."""
    return PatientFactory.create()


@pytest.fixture
def note(patient: Patient) -> Note:
    """A note belonging to `patient`."""
    return NoteFactory.create(patient=patient)


def _condition(patient: Patient | None) -> Condition:
    """Create a minimal active condition for the given patient."""
    return Condition.objects.create(
        patient=patient,
        deleted=False,
        onset_date=datetime.date(2024, 1, 1),
        resolution_date=datetime.date(2024, 1, 1),
        clinical_status="active",
        notes="",
        surgical=False,
    )


@pytest.fixture
def condition(patient: Patient) -> Condition:
    """A condition belonging to the same patient as the note."""
    return _condition(patient)


@pytest.fixture
def foreign_condition(other_patient: Patient) -> Condition:
    """A condition belonging to a different patient than the note."""
    return _condition(other_patient)


@pytest.fixture
def command(note: Note) -> Command:
    """A persisted assess command anchored to `note`, for exercising edit()."""
    return Command.objects.create(
        note=note,
        patient=note.patient,
        state="staged",
        schema_key="assess",
        data={},
        origination_source="plugin",
        anchor_object_type="",
        anchor_object_dbid=0,
    )


# --- narrative max length -------------------------------------------------


def test_narrative_accepts_max_length() -> None:
    """Narrative accepts a value at the 2048 character limit."""
    assert AssessCommand(note_uuid="n", narrative="a" * 2048).narrative == "a" * 2048


def test_narrative_rejects_above_max_length() -> None:
    """Narrative rejects a value over the 2048 character limit."""
    with pytest.raises(ValidationError):
        AssessCommand(note_uuid="n", narrative="a" * 2049)


def test_narrative_rejects_above_max_length_on_assignment() -> None:
    """Narrative is validated when assigned after construction."""
    assess = AssessCommand(note_uuid="n")
    with pytest.raises(ValidationError):
        assess.narrative = "a" * 2049


def test_narrative_defaults_to_none() -> None:
    """Narrative defaults to None."""
    assert AssessCommand(note_uuid="n").narrative is None


# --- condition ownership on originate -------------------------------------


def test_originate_accepts_condition_belonging_to_the_notes_patient(
    note: Note, condition: Condition
) -> None:
    """A condition on the note's own patient originates without error."""
    effect = AssessCommand(note_uuid=str(note.id), condition_id=str(condition.id)).originate()

    assert effect is not None


def test_originate_rejects_condition_belonging_to_another_patient(
    note: Note, foreign_condition: Condition
) -> None:
    """A condition on a different patient is rejected before an effect is emitted."""
    assess = AssessCommand(note_uuid=str(note.id), condition_id=str(foreign_condition.id))

    with pytest.raises(ValidationError, match="does not belong to this command's patient"):
        assess.originate()


def test_originate_rejects_unknown_condition(note: Note) -> None:
    """A condition_id that matches no condition is rejected like any foreign condition."""
    assess = AssessCommand(
        note_uuid=str(note.id), condition_id="8bcb9b2e-0f3e-4f9a-9d9a-4b2c1f7d0a11"
    )

    with pytest.raises(ValidationError, match="does not belong to this command's patient"):
        assess.originate()


def test_originate_rejects_condition_with_no_patient(note: Note) -> None:
    """A condition charted against no patient is rejected; patient is nullable."""
    orphan = _condition(patient=None)
    assess = AssessCommand(note_uuid=str(note.id), condition_id=str(orphan.id))

    with pytest.raises(ValidationError, match="does not belong to this command's patient"):
        assess.originate()


def test_originate_without_condition_id_is_unvalidated(note: Note) -> None:
    """Omitting condition_id skips the ownership check entirely."""
    effect = AssessCommand(note_uuid=str(note.id), narrative="No condition yet").originate()

    assert effect is not None


def test_originate_allows_condition_when_note_is_not_yet_persisted(condition: Condition) -> None:
    """A not-yet-persisted note doesn't cause its condition to be rejected."""
    assess = AssessCommand(
        note_uuid="3f7c1a9e-2b6d-4c8a-9e1f-0a2b3c4d5e6f", condition_id=str(condition.id)
    )

    effect = assess.originate()

    assert effect is not None


# --- condition ownership on edit ------------------------------------------


def test_edit_accepts_condition_belonging_to_the_commands_patient(
    command: Command, condition: Condition
) -> None:
    """Editing resolves the patient through the command when no note_uuid is set."""
    effect = AssessCommand(command_uuid=str(command.id), condition_id=str(condition.id)).edit()

    assert effect is not None


def test_edit_rejects_condition_belonging_to_another_patient(
    command: Command, foreign_condition: Condition
) -> None:
    """Editing a command to point at another patient's condition is rejected."""
    assess = AssessCommand(command_uuid=str(command.id), condition_id=str(foreign_condition.id))

    with pytest.raises(ValidationError, match="does not belong to this command's patient"):
        assess.edit()


def test_edit_allows_condition_when_command_is_not_yet_persisted(condition: Condition) -> None:
    """A not-yet-persisted command doesn't cause its condition to be rejected."""
    assess = AssessCommand(
        command_uuid="3f7c1a9e-2b6d-4c8a-9e1f-0a2b3c4d5e6f", condition_id=str(condition.id)
    )

    effect = assess.edit()

    assert effect is not None


# --- methods that don't write condition_id --------------------------------


@pytest.mark.parametrize("method", ["commit", "delete", "enter_in_error"])
def test_methods_that_do_not_send_values_skip_the_ownership_check(
    command: Command, foreign_condition: Condition, method: str
) -> None:
    """commit/delete/enter_in_error act on an existing command, so they skip validation."""
    assess = AssessCommand(command_uuid=str(command.id), condition_id=str(foreign_condition.id))

    assert getattr(assess, method)() is not None


# --- condition ownership with no note or command anchor -------------------


def test_originate_without_an_anchor_skips_the_ownership_check(condition: Condition) -> None:
    """Without a note or command to resolve the patient from, ownership can't be checked.

    The command still fails on the required note_uuid, but the cross-patient condition
    error is never raised.
    """
    assess = AssessCommand(condition_id=str(condition.id))

    with pytest.raises(ValidationError, match="note_uuid") as exc_info:
        assess.originate()

    assert "does not belong to this command's patient" not in str(exc_info.value)


# --- assessing by ICD-10 code ----------------------------------------------


def test_originate_sends_icd10_code(note: Note) -> None:
    """An ICD-10 code is sent so home-app can reuse a charted condition or create a new one."""
    effect = AssessCommand(note_uuid=str(note.id), icd10_code="E119").originate()

    assert json.loads(effect.payload)["data"]["icd10_code"] == "E119"


@pytest.mark.parametrize("method", ["originate", "edit"])
def test_condition_id_and_icd10_code_are_mutually_exclusive(
    command: Command, condition: Condition, method: str
) -> None:
    """A command names its condition one way, by charted condition or by ICD-10 code."""
    assess = AssessCommand(
        note_uuid=str(command.note.id),
        command_uuid=str(command.id),
        condition_id=str(condition.id),
        icd10_code="E119",
    )

    with pytest.raises(ValidationError, match="either condition_id or icd10_code"):
        getattr(assess, method)()


@pytest.mark.parametrize("empty", ["icd10_code", "condition_id"])
def test_condition_id_and_icd10_code_cannot_both_be_sent_even_when_one_is_empty(
    command: Command, condition: Condition, empty: str
) -> None:
    """Sending both keys, even with one empty, is rejected: the empty one would clear the other."""
    assess = AssessCommand(
        note_uuid=str(command.note.id),
        command_uuid=str(command.id),
        condition_id=None if empty == "condition_id" else str(condition.id),
        icd10_code=None if empty == "icd10_code" else "E119",
    )

    with pytest.raises(ValidationError, match="either condition_id or icd10_code"):
        assess.originate()


# --- onset date ------------------------------------------------------------


def test_originate_sends_approximate_date_of_onset(note: Note) -> None:
    """The onset date is sent as an ISO date."""
    effect = AssessCommand(
        note_uuid=str(note.id),
        icd10_code="E119",
        approximate_date_of_onset=datetime.date(2020, 5, 1),
    ).originate()

    assert json.loads(effect.payload)["data"]["approximate_date_of_onset"] == "2020-05-01"


# --- show in problem list --------------------------------------------------


@pytest.mark.parametrize("show", [True, False])
def test_originate_sends_show_in_problem_list(note: Note, show: bool) -> None:
    """The problem list choice is sent when set."""
    effect = AssessCommand(
        note_uuid=str(note.id), icd10_code="J029", show_in_problem_list=show
    ).originate()

    assert json.loads(effect.payload)["data"]["show_in_problem_list"] is show


def test_originate_omits_show_in_problem_list_when_unset(note: Note) -> None:
    """Leaving the problem list choice out doesn't send it, so the condition keeps its status."""
    effect = AssessCommand(note_uuid=str(note.id), icd10_code="J029").originate()

    assert "show_in_problem_list" not in json.loads(effect.payload)["data"]


# --- category domain -------------------------------------------------------


@pytest.mark.parametrize("domain", list(CategoryDomain))
def test_originate_sends_category_domain(note: Note, domain: CategoryDomain) -> None:
    """Every domain Canvas records is sent as its value."""
    effect = AssessCommand(
        note_uuid=str(note.id), icd10_code="J029", category_domain=domain
    ).originate()

    assert json.loads(effect.payload)["data"]["category_domain"] == domain.value


def test_originate_omits_category_domain_when_unset(note: Note) -> None:
    """Leaving the domain out doesn't send it, so the command keeps its domain."""
    effect = AssessCommand(note_uuid=str(note.id), icd10_code="J029").originate()

    assert "category_domain" not in json.loads(effect.payload)["data"]


def test_category_domain_rejects_an_unknown_value() -> None:
    """Only Canvas's domains are accepted."""
    with pytest.raises(ValidationError):
        AssessCommand(category_domain="housing")  # type: ignore[arg-type]


def test_domain_with_problem_list_off_is_refused(note: Note) -> None:
    """An encounter diagnosis has no domain, as on the command card."""
    command = AssessCommand(
        note_uuid=str(note.id),
        icd10_code="J029",
        show_in_problem_list=False,
        category_domain=CategoryDomain.SDOH,
    )

    with pytest.raises(ValidationError, match="cannot be sent with show_in_problem_list=False"):
        command.originate()


@pytest.mark.parametrize("show", [True, None])
def test_domain_is_accepted_unless_problem_list_is_off(note: Note, show: bool | None) -> None:
    """A problem list item, or a condition keeping its status, can carry a domain."""
    command = AssessCommand(
        note_uuid=str(note.id),
        icd10_code="J029",
        show_in_problem_list=show,
        category_domain=CategoryDomain.SDOH,
    )

    assert command.originate()
