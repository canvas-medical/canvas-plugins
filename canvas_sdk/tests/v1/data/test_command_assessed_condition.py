"""Reading back what a committed Change Diagnosis (updateDiagnosis) assessed.

The rows below use the layout home-app writes: a commit that assessed a condition already on the
chart stores it under `charted_condition` and leaves its own anchor a deleted placeholder; any
other commit anchors the command to the new condition it recorded.
"""

from typing import Any

import pytest

from canvas_sdk.test_utils.factories import (
    AssessmentFactory,
    CanvasUserFactory,
    CommandFactory,
    ConditionFactory,
    NoteFactory,
)
from canvas_sdk.v1.data import Assessment, CanvasUser, Command, Condition, Note


@pytest.fixture
def note(db: None) -> Note:
    """The note the command is charted in."""
    return NoteFactory.create()


@pytest.fixture
def user(db: None) -> CanvasUser:
    """The clinician who commits and enters in error."""
    return CanvasUserFactory.create()


@pytest.fixture
def charted(note: Note) -> Condition:
    """A condition already on the chart, which the commit assessed."""
    return ConditionFactory.create(patient=note.patient)


@pytest.fixture
def charted_assessment(note: Note, charted: Condition) -> Assessment:
    """The assessment the charted commit recorded on that condition."""
    return AssessmentFactory.create(note=note, condition=charted)


@pytest.fixture
def placeholder(note: Note) -> Condition:
    """The command's own anchor, which a charted commit leaves deleted and uncommitted."""
    return ConditionFactory.create(patient=note.patient, deleted=True, committer=None)


def _update_diagnosis(
    note: Note, anchor: Condition, state: str = "committed", **data: Any
) -> Command:
    """An updateDiagnosis command anchored to `anchor`."""
    return CommandFactory.create(
        note=note,
        schema_key="updateDiagnosis",
        state=state,
        data=data,
        anchor_object_type="condition",
        anchor_object_dbid=anchor.dbid,
    )


def _charted_data(charted: Condition, assessment: Assessment) -> dict[str, Any]:
    """The charted_condition value home-app's charted commit writes."""
    return {
        "condition_id": charted.dbid,
        "snapshot": {"assessment_id": assessment.dbid, "categories": []},
    }


@pytest.mark.parametrize("state", ["committed", "entered_in_error"])
def test_charted_commit_returns_the_charted_condition_and_its_assessment(
    note: Note,
    charted: Condition,
    charted_assessment: Assessment,
    placeholder: Condition,
    state: str,
) -> None:
    """Both come back by SDK id, before and after entering in error, while the anchor is the
    deleted placeholder.
    """
    command = _update_diagnosis(
        note, placeholder, state=state, charted_condition=_charted_data(charted, charted_assessment)
    )

    assert command.assessed_condition is not None
    assert command.assessed_condition.id == charted.id
    assert command.assessment is not None
    assert command.assessment.id == charted_assessment.id
    with pytest.raises(Condition.DoesNotExist):
        command.anchor_object  # noqa: B018


def test_charted_commit_picks_its_own_assessment_over_others_in_the_note(
    note: Note, charted: Condition, charted_assessment: Assessment, placeholder: Condition
) -> None:
    """Another assessment of the same condition in the note is not the command's."""
    AssessmentFactory.create(note=note, condition=charted)
    command = _update_diagnosis(
        note, placeholder, charted_condition=_charted_data(charted, charted_assessment)
    )

    assert command.assessment is not None
    assert command.assessment.id == charted_assessment.id


def test_an_entered_in_error_assessment_is_still_returned_flagged(
    note: Note,
    user: CanvasUser,
    charted: Condition,
    charted_assessment: Assessment,
    placeholder: Condition,
) -> None:
    """Undo marks the assessment entered in error; the plugin still reads it, flagged."""
    charted_assessment.entered_in_error = user
    charted_assessment.save()
    command = _update_diagnosis(
        note,
        placeholder,
        state="entered_in_error",
        charted_condition=_charted_data(charted, charted_assessment),
    )

    assert command.assessment is not None
    assert command.assessment.entered_in_error_id == user.dbid


@pytest.mark.parametrize("state", ["committed", "entered_in_error"])
def test_new_code_commit_returns_the_new_condition_and_its_assessment(
    note: Note, state: str
) -> None:
    """A code not on the chart is recorded as the anchor, assessed in this note."""
    new_condition = ConditionFactory.create(patient=note.patient)
    assessment = AssessmentFactory.create(note=note, condition=new_condition)
    AssessmentFactory.create(condition=new_condition)  # the same condition in another note
    command = _update_diagnosis(note, new_condition, state=state)

    assert command.assessed_condition is not None
    assert command.assessed_condition.id == new_condition.id
    assert command.assessment is not None
    assert command.assessment.id == assessment.id


def test_staged_command_returns_none(
    note: Note, charted: Condition, charted_assessment: Assessment
) -> None:
    """Nothing has been assessed before the commit."""
    command = _update_diagnosis(note, charted, state="staged")

    assert command.assessed_condition is None
    assert command.assessment is None


def test_other_commands_return_none(note: Note, charted: Condition) -> None:
    """Only a Change Diagnosis answers, even when another command anchors to a condition."""
    command = CommandFactory.create(
        note=note,
        schema_key="resolveCondition",
        state="committed",
        anchor_object_type="condition",
        anchor_object_dbid=charted.dbid,
    )

    assert command.assessed_condition is None
    assert command.assessment is None


@pytest.mark.parametrize(
    "charted_condition",
    [
        "not a dict",
        {"condition_id": "12", "snapshot": {"assessment_id": 3}},
        {"condition_id": 12, "snapshot": "not a dict"},
        {"condition_id": 12},
    ],
)
def test_a_malformed_charted_key_reads_as_nothing_assessed(
    note: Note, placeholder: Condition, charted_condition: Any
) -> None:
    """Stored data in another shape returns None instead of raising in the plugin."""
    command = _update_diagnosis(note, placeholder, charted_condition=charted_condition)

    assert command.assessed_condition is None
    assert command.assessment is None
