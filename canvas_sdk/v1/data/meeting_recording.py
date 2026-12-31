from django.db import models

from canvas_sdk.v1.data.base import IdentifiableModel, TimestampedModel
from canvas_sdk.v1.data.utils import presigned_url

# Long enough for a transcription service to start downloading, and no longer.
AUDIO_URL_SECONDS = 15 * 60


class MeetingRecordingStatus(models.TextChoices):
    """Where a meeting recording is, in the order a recording that goes well passes through."""

    REQUESTED = "requested", "Requested"
    AWAITING_PERMISSION = "awaiting_permission", "Waiting for permission to record"
    RECORDING = "recording", "Recording"
    UPLOADING = "uploading", "Uploading"
    COMPLETED = "completed", "Completed"
    FAILED = "failed", "Failed"


class MeetingRecording(TimestampedModel, IdentifiableModel):
    """A Zoom meeting Canvas was asked to record for a note.

    The audio is in ``files`` once ``status`` is ``completed``. ``end_reason`` is a short code,
    set when ``status`` is ``completed`` or ``failed``. New codes can be added, so treat one you
    don't know as a recording that ended for some other reason.

    Ended by plan:

    - ``meeting_ended``, ``max_duration``
    - ``guests_left``: everyone but the host's colleagues left, or someone new came after that
    - ``stopped``: by ``StopMeetingRecording``
    - ``stopped_in_zoom``, ``provider_left``: by the people in the meeting

    Cut short, so the audio can lack the end of the meeting:

    - ``recording_permission_withdrawn``, ``connection_lost``

    Never started:

    - ``zoom_not_connected``: the staff member has to connect their Zoom account again
    - ``no_zoom_meeting``: the note's appointment has no Zoom invite link
    - ``shared_meeting``: another patient's appointment around that time has the same link
    - ``already_recording``: the same meeting is being recorded for another note
    - ``meeting_not_started``, ``meeting_not_found``, ``not_the_host``, ``never_started``
    - ``zoom_app_not_allowed``, ``zoom_plan_unsupported``, ``zoom_refused``, ``zoom_unavailable``
    - ``recorder_unavailable``

    Nothing was kept:

    - ``nothing_recorded``, ``upload_failed``, ``recorder_lost``
    - ``recording_revoked``: Zoom required the audio to be deleted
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
    end_reason = models.CharField(max_length=100, blank=True)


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
