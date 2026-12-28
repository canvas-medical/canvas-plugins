import json
from uuid import uuid4

import pytest
from pydantic import ValidationError

from canvas_sdk.effects import EffectType
from canvas_sdk.effects.meeting_recording import StartMeetingRecording, StopMeetingRecording
from canvas_sdk.test_utils.factories import NoteFactory

INVITE = "https://us05web.zoom.us/j/84315220467?pwd=secret-passcode"


@pytest.mark.django_db
def test_start_names_the_note_and_the_meeting() -> None:
    """The payload carries the note as a string and the invite link."""
    note = NoteFactory.create()

    effect = StartMeetingRecording(note_id=note.id, meeting_url=INVITE).apply()

    assert effect.type == EffectType.START_MEETING_RECORDING
    assert json.loads(effect.payload)["data"] == {"note_id": str(note.id), "meeting_url": INVITE}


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
        StartMeetingRecording(note_id=uuid4(), meeting_url=INVITE).apply()
    with pytest.raises(ValidationError, match="does not exist"):
        StopMeetingRecording(note_id=uuid4()).apply()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "url",
    [
        "https://zoom.us.evil.com/j/123?pwd=secret-passcode",
        "https://evilzoom.us/j/123?pwd=secret-passcode",
        "http://zoom.us/j/123?pwd=secret-passcode",
        "https://zoom.us/my/room?pwd=secret-passcode",
        "https://zoom.us/j/abc?pwd=secret-passcode",
        "https://[zoom.us/j/123?pwd=secret-passcode",
        "https://meet.google.com/abc-defg-hij",
        "",
    ],
)
def test_only_a_zoom_invite_is_accepted(url: str) -> None:
    """Anything else is refused, without repeating the passcode in the error."""
    note = NoteFactory.create()

    with pytest.raises(ValidationError, match="not a Zoom invite link") as error:
        StartMeetingRecording(note_id=note.id, meeting_url=url).apply()

    assert "secret-passcode" not in str(error.value)
