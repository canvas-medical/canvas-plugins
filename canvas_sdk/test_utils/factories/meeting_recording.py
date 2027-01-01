import factory

from canvas_sdk.v1.data import MeetingRecording, MeetingRecordingFile
from canvas_sdk.v1.data.meeting_recording import MeetingRecordingStatus


class MeetingRecordingFactory(factory.django.DjangoModelFactory[MeetingRecording]):
    """Factory for creating MeetingRecording."""

    class Meta:
        model = MeetingRecording

    note = factory.SubFactory("canvas_sdk.test_utils.factories.NoteFactory")
    requested_by = factory.SelfAttribute("note.originator")
    status = MeetingRecordingStatus.COMPLETED


class MeetingRecordingFileFactory(factory.django.DjangoModelFactory[MeetingRecordingFile]):
    """Factory for creating MeetingRecordingFile."""

    class Meta:
        model = MeetingRecordingFile

    recording = factory.SubFactory(MeetingRecordingFactory)
    audio = factory.Sequence(lambda n: f"meeting-recordings/{n}.wav")
