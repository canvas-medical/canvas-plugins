from django.db import models

from canvas_sdk.v1.data.base import IdentifiableModel, TimestampedModel
from canvas_sdk.v1.data.utils import presigned_url

# Long enough for a transcription service to start downloading, and no longer.
AUDIO_URL_SECONDS = 15 * 60


class MeetingRecordingStatus(models.TextChoices):
    """Where a meeting recording is, in the order a recording that goes well passes through."""

    REQUESTED = "requested", "Requested"
    JOINING = "joining", "Joining"
    WAITING_ROOM = "waiting_room", "In the waiting room"
    AWAITING_PERMISSION = "awaiting_permission", "Waiting for permission to record"
    RECORDING = "recording", "Recording"
    UPLOADING = "uploading", "Uploading"
    COMPLETED = "completed", "Completed"
    FAILED = "failed", "Failed"


class MeetingRecording(TimestampedModel, IdentifiableModel):
    """A video meeting Canvas was asked to join and record for a note.

    ``failure_reason`` is a short code, such as ``recording_refused``, set only when ``status``
    is ``failed``. The audio is in ``files`` once ``status`` is ``completed``.
    """

    class Meta:
        db_table = "canvas_sdk_data_api_meetingrecording_001"

    note = models.ForeignKey(
        "v1.Note", on_delete=models.DO_NOTHING, related_name="meeting_recordings"
    )
    requested_by = models.ForeignKey(
        "v1.CanvasUser", on_delete=models.DO_NOTHING, related_name="meeting_recordings"
    )
    status = models.CharField(choices=MeetingRecordingStatus.choices, max_length=30)
    failure_reason = models.CharField(max_length=100, blank=True)


class MeetingRecordingFile(TimestampedModel, IdentifiableModel):
    """One participant's audio from a meeting: a WAV file on the whole meeting's timeline.

    Every file of a recording starts at the same moment and holds silence while its participant
    said nothing, so times in different files compare. A participant who leaves and comes back
    can have more than one file.
    """

    class Meta:
        db_table = "canvas_sdk_data_api_meetingrecordingfile_001"

    recording = models.ForeignKey(
        "v1.MeetingRecording", on_delete=models.DO_NOTHING, related_name="files"
    )
    is_host = models.BooleanField(default=False)
    audio = models.FileField()

    @property
    def audio_url(self) -> str:
        """A link to the audio that works for 15 minutes. Anyone holding it can listen."""
        return presigned_url(self.audio.name, expires_in=AUDIO_URL_SECONDS)


__exports__ = ("MeetingRecording", "MeetingRecordingFile", "MeetingRecordingStatus")
