from typing import Any
from uuid import UUID

from pydantic import Field
from pydantic_core import InitErrorDetails

from canvas_sdk.effects.base import EffectType, _BaseEffect
from canvas_sdk.v1.data import Note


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
    An Effect that records the Zoom meeting of a note's appointment.

    The staff member whose action produced the effect must have connected their Zoom account to
    Canvas, and must be in the meeting as its host. The effect of an event nobody on staff caused,
    such as a cron task, is refused.

    A successful ``apply()`` means the request is well formed, not that recording started: follow
    the ``MEETING_RECORDING_UPDATED`` event, or read the note's ``MeetingRecording``, whose
    ``end_reason`` says why a recording could not start. Canvas refuses a second recording for a
    note while one is under way.
    """

    class Meta:
        effect_type = EffectType.START_MEETING_RECORDING


class StopMeetingRecording(_MeetingRecordingEffect):
    """
    An Effect that ends the recording of a note's meeting. The meeting goes on.

    What was recorded until then is kept. Nothing happens when no recording is under way.
    """

    class Meta:
        effect_type = EffectType.STOP_MEETING_RECORDING


__exports__ = ("StartMeetingRecording", "StopMeetingRecording")
