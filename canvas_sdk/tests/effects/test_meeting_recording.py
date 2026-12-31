import json
from uuid import uuid4

import pytest
from pydantic import ValidationError

from canvas_sdk.effects import EffectType
from canvas_sdk.effects.meeting_recording import StartMeetingRecording, StopMeetingRecording
from canvas_sdk.test_utils.factories import NoteFactory


@pytest.mark.django_db
def test_start_names_the_note() -> None:
    """Canvas finds the meeting in the note's appointment, so the payload has no link."""
    note = NoteFactory.create()

    effect = StartMeetingRecording(note_id=note.id).apply()

    assert effect.type == EffectType.START_MEETING_RECORDING
    assert json.loads(effect.payload)["data"] == {"note_id": str(note.id)}


@pytest.mark.django_db
def test_stop_names_the_note() -> None:
    """Stopping needs only the note, since it has one recording under way at most."""
    note = NoteFactory.create()

    effect = StopMeetingRecording(note_id=note.id).apply()

    assert effect.type == EffectType.STOP_MEETING_RECORDING
    assert json.loads(effect.payload)["data"] == {"note_id": str(note.id)}


@pytest.mark.django_db
def test_an_unknown_note_is_refused() -> None:
    """A recording always belongs to a note that exists."""
    with pytest.raises(ValidationError, match="does not exist"):
        StartMeetingRecording(note_id=uuid4()).apply()
    with pytest.raises(ValidationError, match="does not exist"):
        StopMeetingRecording(note_id=uuid4()).apply()
