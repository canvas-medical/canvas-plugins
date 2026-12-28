from typing import Any
from urllib.parse import urlparse
from uuid import UUID

from pydantic import Field
from pydantic_core import InitErrorDetails

from canvas_sdk.effects.base import EffectType, _BaseEffect
from canvas_sdk.v1.data import Note


def is_zoom_invite(url: str) -> bool:
    """Whether the URL is a Zoom invite link, such as https://acme.zoom.us/j/123?pwd=abc."""
    try:
        parsed = urlparse(url)
        host = parsed.hostname or ""
    except ValueError:
        return False
    path = parsed.path.strip("/").split("/")
    return (
        parsed.scheme == "https"
        and (host == "zoom.us" or host.endswith(".zoom.us"))
        and len(path) == 2
        and path[0] == "j"
        and path[1].isascii()
        and path[1].isdigit()
    )


class _MeetingRecordingEffect(_BaseEffect):
    note_id: UUID = Field(strict=False)

    def _get_error_details(self, method: Any) -> list[InitErrorDetails]:
        errors = super()._get_error_details(method)
        if not Note.objects.filter(id=self.note_id).exists():
            errors.append(
                self._create_error_detail(
                    "value", f"Note with id '{self.note_id}' does not exist.", self.note_id
                )
            )
        return errors

    @property
    def values(self) -> dict[str, Any]:
        """The note the meeting is for."""
        return {"note_id": str(self.note_id)}


class StartMeetingRecording(_MeetingRecordingEffect):
    """
    An Effect that sends Canvas's recording bot to a Zoom meeting.

    The bot joins as a visible participant and records only once the meeting's host allows it.
    A successful ``apply()`` means the request is well formed, not that the bot got in: follow
    the ``MEETING_RECORDING_UPDATED`` event, or read the note's ``MeetingRecording``. Canvas
    refuses a second recording for a note while one is under way.

    ``meeting_url`` is the invite link, ``https://<anything>.zoom.us/j/<meeting number>``.
    """

    class Meta:
        effect_type = EffectType.START_MEETING_RECORDING

    meeting_url: str

    def _get_error_details(self, method: Any) -> list[InitErrorDetails]:
        errors = super()._get_error_details(method)
        if not is_zoom_invite(self.meeting_url):
            # The link itself is left out: it can carry the meeting's passcode.
            errors.append(
                self._create_error_detail("value", "meeting_url is not a Zoom invite link.", None)
            )
        return errors

    @property
    def values(self) -> dict[str, Any]:
        """The note and the meeting to join."""
        return {**super().values, "meeting_url": self.meeting_url}


class StopMeetingRecording(_MeetingRecordingEffect):
    """
    An Effect that makes the recording bot leave the meeting it is in for a note.

    What was recorded until then is kept. Nothing happens when no recording is under way.
    """

    class Meta:
        effect_type = EffectType.STOP_MEETING_RECORDING


__exports__ = ("StartMeetingRecording", "StopMeetingRecording")
