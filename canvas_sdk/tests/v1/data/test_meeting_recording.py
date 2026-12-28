from urllib.parse import parse_qs, urlparse

import pytest
from pytest_django.fixtures import SettingsWrapper

from canvas_sdk.test_utils.factories import MeetingRecordingFactory, MeetingRecordingFileFactory
from canvas_sdk.v1.data import MeetingRecording


@pytest.mark.django_db
def test_a_notes_recording_and_its_files_are_reachable() -> None:
    """A plugin goes from the note to each participant's audio."""
    recording = MeetingRecordingFactory.create()
    host = MeetingRecordingFileFactory.create(recording=recording, is_host=True)
    guest = MeetingRecordingFileFactory.create(recording=recording)
    MeetingRecordingFileFactory.create()

    found = MeetingRecording.objects.get(note__id=recording.note.id)

    assert set(found.files.all()) == {host, guest}
    assert found.files.get(is_host=True) == host
    assert recording.note.meeting_recordings.get() == recording


@pytest.mark.django_db
def test_audio_url_is_signed_and_short_lived(settings: SettingsWrapper) -> None:
    """The link points at the customer's own prefix and expires in 15 minutes."""
    settings.AWS_ACCESS_KEY_ID = "key"
    settings.AWS_SECRET_ACCESS_KEY = "secret"
    settings.AWS_REGION = "us-west-2"
    settings.MEDIA_S3_BUCKET_NAME = "bucket"
    settings.CUSTOMER_IDENTIFIER = "acme"
    file = MeetingRecordingFileFactory.create(audio="meeting-recordings/a.wav")

    url = urlparse(file.audio_url)

    assert url.path == "/acme/meeting-recordings/a.wav"
    assert parse_qs(url.query)["X-Amz-Expires"] == ["900"]
