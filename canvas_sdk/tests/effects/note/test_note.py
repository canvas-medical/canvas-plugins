import datetime
import json
from collections.abc import Generator
from typing import Any
from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest
from django.utils import timezone
from pydantic_core import ValidationError

from canvas_generated.messages.effects_pb2 import EffectType
from canvas_sdk.effects.note.note import Note
from canvas_sdk.test_utils.factories import (
    AppointmentFactory,
    ClaimFactory,
    ClaimQueueFactory,
    NoteFactory,
    NoteTypeFactory,
)
from canvas_sdk.v1.data.claim import ClaimQueues
from canvas_sdk.v1.data.note import (
    CurrentNoteStateEvent,
    NoteStates,
    NoteType,
    NoteTypeCategories,
)
from canvas_sdk.v1.data.note import Note as NoteModel


@pytest.fixture
def mock_db_queries() -> Generator[dict[str, MagicMock]]:
    """Mock all database queries to return True/exist by default."""
    with (
        patch("canvas_sdk.v1.data.PracticeLocation.objects") as mock_pl,
        patch("canvas_sdk.v1.data.Staff.objects") as mock_staff,
        patch("canvas_sdk.v1.data.Patient.objects") as mock_patient,
        patch("canvas_sdk.v1.data.Note.objects") as mock_note,
        patch("canvas_sdk.v1.data.NoteType.objects") as mock_note_type,
    ):
        # Setup default behaviors
        mock_pl.filter.return_value.exists.return_value = True
        mock_staff.filter.return_value.exists.return_value = True
        mock_patient.filter.return_value.exists.return_value = True
        mock_note.filter.return_value.exists.return_value = True

        # Note type default behavior
        mock_note_type.values_list.return_value.filter.return_value.first.return_value = (
            NoteTypeCategories.ENCOUNTER
        )

        yield {
            "practice_location": mock_pl,
            "staff": mock_staff,
            "patient": mock_patient,
            "note": mock_note,
            "note_type": mock_note_type,
        }


@pytest.fixture
def valid_note_data() -> dict[str, Any]:
    """Valid data for creating a Note."""
    return {
        "practice_location_id": str(uuid4()),
        "provider_id": str(uuid4()),
        "note_type_id": str(uuid4()),
        "datetime_of_service": datetime.datetime.now(),
        "patient_id": str(uuid4()),
        "title": "Test Note",
    }


def test_create_note_success(
    mock_db_queries: dict[str, MagicMock], valid_note_data: dict[str, Any]
) -> None:
    """Test successful note creation."""
    note = Note(**valid_note_data)
    effect = note.create()
    assert effect.type == EffectType.CREATE_NOTE
    payload = json.loads(effect.payload)
    assert payload["data"]["note_type_id"] == valid_note_data["note_type_id"]
    assert payload["data"]["patient_id"] == valid_note_data["patient_id"]
    assert payload["data"]["title"] == "Test Note"
    assert "instance_id" not in payload["data"]


def test_create_note_missing_required_fields(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test note creation with missing required fields."""
    note = Note(practice_location_id=str(uuid4()), provider_id=str(uuid4()))

    with pytest.raises(ValidationError) as exc_info:
        note.create()

    errors = exc_info.value.errors()
    error_fields = [e["msg"] for e in errors]
    assert "Field 'note_type_id' is required to create a note." in error_fields
    assert "Field 'datetime_of_service' is required to create a note." in error_fields
    assert "Field 'patient_id' is required to create a note." in error_fields


def test_create_note_with_instance_id_passes(
    mock_db_queries: dict[str, MagicMock], valid_note_data: dict[str, Any]
) -> None:
    """Test that providing instance_id for create does not raise error."""
    mock_db_queries["note"].filter.return_value.exists.return_value = False

    valid_note_data["instance_id"] = str(uuid4())
    note = Note(**valid_note_data)

    effect = note.create()
    assert effect.type == EffectType.CREATE_NOTE

    payload = json.loads(effect.payload)
    assert payload["data"]["instance_id"] == note.instance_id


def test_note_update_success(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test successful note update."""
    note = Note(instance_id=str(uuid4()))
    note.title = "Updated Title"
    note.datetime_of_service = datetime.datetime.now()

    effect = note.update()

    assert effect.type == EffectType.UPDATE_NOTE
    payload = json.loads(effect.payload)
    assert payload["data"]["title"] == "Updated Title"
    assert "datetime_of_service" in payload["data"]
    # Should not include unchanged fields
    assert "patient_id" not in payload["data"]
    assert "note_type_id" not in payload["data"]


def test_note_update_prevents_changing_immutable_fields(
    mock_db_queries: dict[str, MagicMock],
) -> None:
    """Test that updating patient_id raises error."""
    note = Note(instance_id=str(uuid4()))
    note.patient_id = str(uuid4())

    with pytest.raises(ValidationError) as exc_info:
        note.update()

    errors = exc_info.value.errors()
    error_messages = [str(e) for e in errors]
    assert any("patient_id' cannot be updated" in msg for msg in error_messages)


def test_note_update_no_changes_fails(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test that update with no changes raises error."""
    note = Note(instance_id=str(uuid4()))
    with pytest.raises(ValueError) as exc_info:
        note.update()

    assert "No fields have been modified" in str(exc_info.value)


def test_note_update_missing_instance_id(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test that update without instance_id raises error."""
    note = Note(practice_location_id=str(uuid4()), provider_id=str(uuid4()))
    note.title = "New Title"

    with pytest.raises(ValidationError) as exc_info:
        note.update()

    errors = exc_info.value.errors()
    assert any("instance_id' is required to update" in str(e) for e in errors)


def test_note_nonexistent_references(
    mock_db_queries: dict[str, MagicMock], valid_note_data: dict[str, Any]
) -> None:
    """Test validation when referenced entities don't exist."""
    mock_db_queries["patient"].filter.return_value.exists.return_value = False
    mock_db_queries["practice_location"].filter.return_value.exists.return_value = False
    mock_db_queries["staff"].filter.return_value.exists.return_value = False

    note = Note(**valid_note_data)

    with pytest.raises(ValidationError) as exc_info:
        note.create()

    errors = exc_info.value.errors()
    error_messages = [str(e) for e in errors]
    assert any("Practice location with ID" in msg for msg in error_messages)
    assert any("Patient with ID" in msg for msg in error_messages)
    assert any("Provider with ID" in msg for msg in error_messages)


def test_note_nonexistent_note_type(
    mock_db_queries: dict[str, MagicMock], valid_note_data: dict[str, Any]
) -> None:
    """Test when note type doesn't exist."""
    mock_note_type = mock_db_queries["note_type"]
    mock_note_type.values_list.return_value.filter.return_value.first.return_value = None

    note = Note(**valid_note_data)

    with pytest.raises(ValidationError) as exc_info:
        note.create()

    errors = exc_info.value.errors()
    assert any("Note type with ID" in str(e) and "does not exist" in str(e) for e in errors)


def test_note_create_existing_note(
    mock_db_queries: dict[str, MagicMock], valid_note_data: dict[str, Any]
) -> None:
    """Test creating a note that already exists."""
    mock_db_queries["note"].filter.return_value.exists.return_value = True

    note = Note(instance_id=str(uuid4()))
    note.title = "New Note"

    with pytest.raises(ValidationError) as exc_info:
        note.create()

    errors = exc_info.value.errors()
    assert any("Note with ID" in str(e) and "already exists" in str(e) for e in errors)


def test_note_update_nonexistent_note(
    mock_db_queries: dict[str, MagicMock], valid_note_data: dict[str, Any]
) -> None:
    """Test updating a note that doesn't exist."""
    mock_db_queries["note"].filter.return_value.exists.return_value = False

    note = Note(instance_id=str(uuid4()))
    note.title = "Updated"

    with pytest.raises(ValidationError) as exc_info:
        note.update()

    errors = exc_info.value.errors()
    assert any("Note with ID" in str(e) and "does not exist" in str(e) for e in errors)


def test_note_all_prohibited_categories_rejected(
    mock_db_queries: dict[str, MagicMock], valid_note_data: dict[str, Any]
) -> None:
    """Test that all prohibited note type categories are rejected."""
    prohibited_categories = [
        NoteTypeCategories.APPOINTMENT,
        NoteTypeCategories.SCHEDULE_EVENT,
        NoteTypeCategories.MESSAGE,
        NoteTypeCategories.LETTER,
    ]

    for category in prohibited_categories:
        mock_note_type = mock_db_queries["note_type"]
        mock_note_type.values_list.return_value.filter.return_value.first.return_value = category

        note = Note(**valid_note_data)

        with pytest.raises(ValidationError) as exc_info:
            note.create()

        errors = exc_info.value.errors()
        assert any(f"Visit note type cannot be of type: {category}" in str(e) for e in errors)


def test_note_update_only_allowed_fields(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test that only title and datetime_of_service can be updated."""
    instance_id = str(uuid4())
    note = Note(instance_id=instance_id)

    # These should work
    note.title = "Updated Title"
    note.datetime_of_service = datetime.datetime(2024, 1, 1, 10, 0)

    effect = note.update()
    payload = json.loads(effect.payload)

    # Check that only the changed fields and instance_id are in payload
    assert set(payload["data"].keys()) == {"instance_id", "title", "datetime_of_service"}
    assert payload["data"]["title"] == "Updated Title"
    assert payload["data"]["datetime_of_service"] == "2024-01-01T10:00:00"


def test_note_partial_update(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test updating only one field."""
    note = Note(instance_id=str(uuid4()))
    note.title = "Only Title Updated"

    effect = note.update()
    payload = json.loads(effect.payload)

    # Should only contain instance_id and title
    assert set(payload["data"].keys()) == {"instance_id", "title"}
    assert payload["data"]["title"] == "Only Title Updated"


def test_note_create_with_all_fields(
    mock_db_queries: dict[str, MagicMock], valid_note_data: dict[str, Any]
) -> None:
    """Test creating a note with all possible fields."""
    note = Note(**valid_note_data)
    effect = note.create()

    payload = json.loads(effect.payload)
    expected_fields = {
        "practice_location_id",
        "provider_id",
        "note_type_id",
        "datetime_of_service",
        "patient_id",
        "title",
    }
    assert set(payload["data"].keys()) == expected_fields

    # Verify datetime is serialized as ISO format string
    assert isinstance(payload["data"]["datetime_of_service"], str)


def test_note_create_without_optional_title(
    mock_db_queries: dict[str, MagicMock], valid_note_data: dict[str, Any]
) -> None:
    """Test creating a note without the optional title field."""
    del valid_note_data["title"]

    note = Note(**valid_note_data)
    effect = note.create()

    payload = json.loads(effect.payload)
    assert "title" not in payload["data"]
    assert effect.type == EffectType.CREATE_NOTE


def test_note_multiple_validation_errors(
    mock_db_queries: dict[str, MagicMock], valid_note_data: dict[str, Any]
) -> None:
    """Test that multiple validation errors are collected and reported together."""
    # Make all validations fail
    mock_db_queries["practice_location"].filter.return_value.exists.return_value = False
    mock_db_queries["staff"].filter.return_value.exists.return_value = False

    note = Note(
        practice_location_id=str(uuid4()),
        provider_id=str(uuid4()),
        # Missing required fields
    )

    with pytest.raises(ValidationError) as exc_info:
        note.create()

    errors = exc_info.value.errors()
    error_messages = [e["msg"] for e in errors]

    # Should have errors for:
    # - 3 missing required fields (note_type_id, datetime_of_service, patient_id)
    # - 2 invalid references (practice_location, provider)
    assert len(errors) == 5

    # Check specific error messages
    assert "Field 'note_type_id' is required to create a note." in error_messages
    assert "Field 'datetime_of_service' is required to create a note." in error_messages
    assert "Field 'patient_id' is required to create a note." in error_messages
    assert any("Practice location with ID" in msg for msg in error_messages)
    assert any("Provider with ID" in msg for msg in error_messages)


def test_push_charges_missing_instance_id(mock_db_queries: dict[str, MagicMock]) -> None:
    """push_charges should require an instance_id before attempting to push."""
    note = Note()

    with pytest.raises(ValidationError) as exc_info:
        note.push_charges()

    errors = exc_info.value.errors()
    msgs = [e["msg"] for e in errors]
    assert "Field 'instance_id' is required." in msgs


def test_push_charges_note_does_not_exist(
    mock_db_queries: dict[str, MagicMock],
) -> None:
    """If the note instance_id does not match a persisted Note, raise a ValidationError."""
    instance_id = str(uuid4())
    # Ensure the DB returns no note for this id
    mock_db_queries["note"].filter.return_value.first.return_value = None

    note = Note(instance_id=instance_id)

    with pytest.raises(ValidationError) as exc_info:
        note.push_charges()

    errors = exc_info.value.errors()
    msgs = [e["msg"] for e in errors]
    assert f"Note with ID {instance_id} does not exist." in msgs


def test_push_charges_note_not_billable(
    mock_db_queries: dict[str, MagicMock],
) -> None:
    """If the note exists but its note_type_version is not billable, raise a ValidationError."""
    instance_id = str(uuid4())

    # create a fake persisted note with a non-billable note_type_version
    fake_note = MagicMock()
    fake_note.note_type_version = MagicMock(is_billable=False)
    mock_db_queries["note"].filter.return_value.first.return_value = fake_note

    note = Note(instance_id=instance_id)

    with pytest.raises(ValidationError) as exc_info:
        note.push_charges()

    errors = exc_info.value.errors()
    msgs = [e["msg"] for e in errors]
    # message includes that the note type is not billable
    assert any("is not billable and has no associated claim" in m for m in msgs)


def test_push_charges_success(mock_db_queries: dict[str, MagicMock]) -> None:
    """When the note exists and is billable, push_charges returns a PUSH_NOTE_CHARGES effect."""
    instance_id = str(uuid4())

    fake_note = MagicMock()
    fake_note.note_type_version = MagicMock(is_billable=True)
    fake_note.current_state = MagicMock(state=NoteStates.NEW)
    mock_db_queries["note"].filter.return_value.first.return_value = fake_note

    note = Note(instance_id=instance_id)
    effect = note.push_charges()

    assert effect.type == EffectType.PUSH_NOTE_CHARGES
    payload = json.loads(effect.payload)
    assert payload["data"]["note"] == instance_id


def test_lock_note_missing_instance_id(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test that lock requires an instance_id."""
    note = Note()

    with pytest.raises(ValidationError) as exc_info:
        note.lock()

    errors = exc_info.value.errors()
    msgs = [e["msg"] for e in errors]
    assert "Field 'instance_id' is required." in msgs


def test_lock_note_does_not_exist(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test that lock fails when the note does not exist."""
    instance_id = str(uuid4())
    mock_db_queries["note"].filter.return_value.first.return_value = None

    note = Note(instance_id=instance_id)

    with pytest.raises(ValidationError) as exc_info:
        note.lock()

    errors = exc_info.value.errors()
    msgs = [e["msg"] for e in errors]
    assert f"Note with ID {instance_id} does not exist." in msgs


def test_sign_note_missing_instance_id(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test that sign requires an instance_id."""
    note = Note()

    with pytest.raises(ValidationError) as exc_info:
        note.sign()

    errors = exc_info.value.errors()
    msgs = [e["msg"] for e in errors]
    assert "Field 'instance_id' is required." in msgs


def test_sign_note_does_not_exist(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test that sign fails when the note does not exist."""
    instance_id = str(uuid4())
    mock_db_queries["note"].filter.return_value.first.return_value = None

    note = Note(instance_id=instance_id)

    with pytest.raises(ValidationError) as exc_info:
        note.sign()

    errors = exc_info.value.errors()
    msgs = [e["msg"] for e in errors]
    assert f"Note with ID {instance_id} does not exist." in msgs


def test_sign_note_no_signature_required(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test that sign fails when the note type does not require a signature."""
    instance_id = str(uuid4())

    fake_note = MagicMock()
    fake_note.current_state = MagicMock(state=NoteStates.LOCKED)
    fake_note.note_type_version = MagicMock(is_sig_required=False)
    mock_db_queries["note"].filter.return_value.first.return_value = fake_note

    note = Note(instance_id=instance_id)

    with pytest.raises(ValidationError) as exc_info:
        note.sign()

    errors = exc_info.value.errors()
    msgs = [e["msg"] for e in errors]
    assert "Cannot sign a note that does not require a signature." in msgs


def test_lock_success(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test successful note lock."""
    instance_id = str(uuid4())

    fake_note = MagicMock()
    fake_note.current_state = MagicMock(state=NoteStates.NEW)
    fake_note.note_type_version = MagicMock(
        name="Visit Note", category=NoteTypeCategories.ENCOUNTER
    )
    mock_db_queries["note"].filter.return_value.first.return_value = fake_note

    note = Note(instance_id=instance_id)
    effect = note.lock()

    assert effect.type == EffectType.LOCK_NOTE
    payload = json.loads(effect.payload)
    assert payload["data"]["note"] == instance_id


def test_unlock_success(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test successful note unlock."""
    instance_id = str(uuid4())

    fake_note = MagicMock()
    fake_note.current_state = MagicMock(state=NoteStates.LOCKED)
    fake_note.note_type_version = MagicMock(
        name="Visit Note", category=NoteTypeCategories.ENCOUNTER
    )
    mock_db_queries["note"].filter.return_value.first.return_value = fake_note

    note = Note(instance_id=instance_id)
    effect = note.unlock()

    assert effect.type == EffectType.UNLOCK_NOTE
    payload = json.loads(effect.payload)
    assert payload["data"]["note"] == instance_id


def test_sign_success(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test successful note sign."""
    instance_id = str(uuid4())

    fake_note = MagicMock()
    fake_note.current_state = MagicMock(state=NoteStates.LOCKED)
    fake_note.note_type_version = MagicMock(
        name="Visit Note", category=NoteTypeCategories.ENCOUNTER, is_sig_required=True
    )
    mock_db_queries["note"].filter.return_value.first.return_value = fake_note

    note = Note(instance_id=instance_id)
    effect = note.sign()

    assert effect.type == EffectType.SIGN_NOTE
    payload = json.loads(effect.payload)
    assert payload["data"]["note"] == instance_id


@pytest.mark.parametrize(
    "category",
    [NoteTypeCategories.MESSAGE, NoteTypeCategories.LETTER],
    ids=[
        "message",
        "category",
    ],
)
def test_note_state_change_unsupported_note_type(
    mock_db_queries: dict[str, MagicMock], category: NoteTypeCategories
) -> None:
    """Test that state changes are rejected for unsupported note types."""
    instance_id = str(uuid4())

    fake_note = MagicMock()
    fake_note.current_state = MagicMock(state=NoteStates.NEW)
    fake_note.note_type_version = MagicMock(name=category, category=category)
    mock_db_queries["note"].filter.return_value.first.return_value = fake_note

    note = Note(instance_id=instance_id)

    with pytest.raises(ValidationError) as exc_info:
        note.lock()

    errors = exc_info.value.errors()
    msgs = [e["msg"] for e in errors]
    assert any(
        f"Note with note type {fake_note.note_type_version.name} cannot perform action 'lock'." in m
        for m in msgs
    )


def test_check_in_note_not_appointment(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test that check_in raises an error when the note is not an appointment."""
    instance_id = str(uuid4())

    fake_note = MagicMock()
    fake_note.current_state = MagicMock(state=NoteStates.NEW)
    fake_note.note_type_version = MagicMock(
        name="Visit Note", category=NoteTypeCategories.ENCOUNTER
    )
    mock_db_queries["note"].filter.return_value.first.return_value = fake_note

    note = Note(instance_id=instance_id)

    with pytest.raises(ValidationError) as exc_info:
        note.check_in()

    errors = exc_info.value.errors()
    msgs = [e["msg"] for e in errors]
    assert "Only appointments can be checked in or marked as no-show." in msgs


def test_no_show_note_not_appointment(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test that no_show raises an error when the note is not an appointment."""
    instance_id = str(uuid4())

    fake_note = MagicMock()
    fake_note.current_state = MagicMock(state=NoteStates.NEW)
    fake_note.note_type_version = MagicMock(
        name="Visit Note", category=NoteTypeCategories.ENCOUNTER
    )
    mock_db_queries["note"].filter.return_value.first.return_value = fake_note

    note = Note(instance_id=instance_id)

    with pytest.raises(ValidationError) as exc_info:
        note.no_show()

    errors = exc_info.value.errors()
    msgs = [e["msg"] for e in errors]
    assert "Only appointments can be checked in or marked as no-show." in msgs


def test_check_in_success(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test successful check_in for an appointment."""
    instance_id = str(uuid4())

    fake_note = MagicMock()
    fake_note.current_state = MagicMock(state=NoteStates.NEW)
    fake_note.note_type_version = MagicMock(
        name="Appointment", category=NoteTypeCategories.APPOINTMENT
    )
    mock_db_queries["note"].filter.return_value.first.return_value = fake_note

    note = Note(instance_id=instance_id)
    effect = note.check_in()

    assert effect.type == EffectType.CHECK_IN_NOTE
    payload = json.loads(effect.payload)
    assert payload["data"]["note"] == instance_id


def test_no_show_success(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test successful no_show for an appointment."""
    instance_id = str(uuid4())

    fake_note = MagicMock()
    fake_note.current_state = MagicMock(state=NoteStates.NEW)
    fake_note.note_type_version = MagicMock(
        name="Appointment", category=NoteTypeCategories.APPOINTMENT
    )
    mock_db_queries["note"].filter.return_value.first.return_value = fake_note

    note = Note(instance_id=instance_id)
    effect = note.no_show()

    assert effect.type == EffectType.NO_SHOW_NOTE
    payload = json.loads(effect.payload)
    assert payload["data"]["note"] == instance_id


def test_create_note_with_related_data(
    mock_db_queries: dict[str, MagicMock], valid_note_data: dict[str, Any]
) -> None:
    """Test creating a note with related_data."""
    related_data = {"custom_field": "custom_value", "nested": {"key": "value"}}
    valid_note_data["related_data"] = related_data

    note = Note(**valid_note_data)
    effect = note.create()

    assert effect.type == EffectType.CREATE_NOTE
    payload = json.loads(effect.payload)
    assert payload["data"]["related_data"] == related_data


def test_update_note_related_data(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test updating a note's related_data."""
    instance_id = str(uuid4())
    related_data = {"updated_field": "updated_value"}

    note = Note(instance_id=instance_id)
    note.related_data = related_data

    effect = note.update()

    assert effect.type == EffectType.UPDATE_NOTE
    payload = json.loads(effect.payload)
    assert payload["data"]["related_data"] == related_data
    assert payload["data"]["instance_id"] == instance_id


def test_delete_note_missing_instance_id(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test that delete requires an instance_id."""
    note = Note()

    with pytest.raises(ValidationError) as exc_info:
        note.delete()

    errors = exc_info.value.errors()
    msgs = [e["msg"] for e in errors]
    assert "Field 'instance_id' is required." in msgs


def test_delete_note_does_not_exist(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test that delete fails when the note does not exist."""
    instance_id = str(uuid4())
    mock_db_queries["note"].filter.return_value.first.return_value = None

    note = Note(instance_id=instance_id)

    with pytest.raises(ValidationError) as exc_info:
        note.delete()

    errors = exc_info.value.errors()
    msgs = [e["msg"] for e in errors]
    assert f"Note with ID {instance_id} does not exist." in msgs


def test_delete_success(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test successful note delete."""
    instance_id = str(uuid4())

    fake_note = MagicMock()
    fake_note.current_state = MagicMock(state=NoteStates.NEW)
    fake_note.note_type_version = MagicMock(
        name="Visit Note", category=NoteTypeCategories.ENCOUNTER
    )
    mock_db_queries["note"].filter.return_value.first.return_value = fake_note

    note = Note(instance_id=instance_id)
    effect = note.delete()

    assert effect.type == EffectType.DELETE_NOTE
    payload = json.loads(effect.payload)
    assert payload["data"]["note"] == instance_id


def test_undelete_success(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test successful note undelete."""
    instance_id = str(uuid4())

    fake_note = MagicMock()
    fake_note.current_state = MagicMock(state=NoteStates.DELETED)
    fake_note.note_type_version = MagicMock(
        name="Visit Note", category=NoteTypeCategories.ENCOUNTER
    )
    mock_db_queries["note"].filter.return_value.first.return_value = fake_note

    note = Note(instance_id=instance_id)
    effect = note.undelete()

    assert effect.type == EffectType.UNDELETE_NOTE
    payload = json.loads(effect.payload)
    assert payload["data"]["note"] == instance_id


def test_discharge_success(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test successful inpatient note discharge."""
    instance_id = str(uuid4())

    fake_note = MagicMock()
    fake_note.current_state = MagicMock(state=NoteStates.NEW)
    fake_note.note_type_version = MagicMock(
        name="Inpatient Note", category=NoteTypeCategories.INPATIENT
    )
    mock_db_queries["note"].filter.return_value.first.return_value = fake_note

    note = Note(instance_id=instance_id)
    effect = note.discharge()

    assert effect.type == EffectType.DISCHARGE_NOTE
    payload = json.loads(effect.payload)
    assert payload["data"]["note"] == instance_id


def test_update_note_supervising_provider(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test updating a note's supervising provider."""
    instance_id = str(uuid4())
    supervising_provider_id = str(uuid4())

    note = Note(instance_id=instance_id)
    note.supervising_provider_id = supervising_provider_id

    effect = note.update()

    assert effect.type == EffectType.UPDATE_NOTE
    payload = json.loads(effect.payload)
    assert payload["data"]["supervising_provider_id"] == supervising_provider_id
    assert payload["data"]["instance_id"] == instance_id


def test_create_note_with_supervising_provider(
    mock_db_queries: dict[str, MagicMock], valid_note_data: dict[str, Any]
) -> None:
    """Test creating a note with a supervising provider."""
    supervising_provider_id = str(uuid4())
    valid_note_data["supervising_provider_id"] = supervising_provider_id

    note = Note(**valid_note_data)
    effect = note.create()

    assert effect.type == EffectType.CREATE_NOTE
    payload = json.loads(effect.payload)
    assert payload["data"]["supervising_provider_id"] == supervising_provider_id


def test_note_nonexistent_supervising_provider(
    mock_db_queries: dict[str, MagicMock], valid_note_data: dict[str, Any]
) -> None:
    """Test validation when the supervising provider does not exist."""
    mock_db_queries["staff"].filter.return_value.exists.return_value = False
    valid_note_data["supervising_provider_id"] = str(uuid4())

    note = Note(**valid_note_data)

    with pytest.raises(ValidationError) as exc_info:
        note.create()

    errors = exc_info.value.errors()
    assert any("Supervising provider with ID" in str(e) for e in errors)


def test_discharge_note_not_inpatient(mock_db_queries: dict[str, MagicMock]) -> None:
    """Test that discharge raises an error when the note is not an inpatient note."""
    instance_id = str(uuid4())

    fake_note = MagicMock()
    fake_note.current_state = MagicMock(state=NoteStates.NEW)
    fake_note.note_type_version = MagicMock(
        name="Visit Note", category=NoteTypeCategories.ENCOUNTER
    )
    mock_db_queries["note"].filter.return_value.first.return_value = fake_note

    note = Note(instance_id=instance_id)

    with pytest.raises(ValidationError) as exc_info:
        note.discharge()

    errors = exc_info.value.errors()
    msgs = [e["msg"] for e in errors]
    assert "Only inpatient notes can be discharged." in msgs


def _note_in_state(
    state: NoteStates,
    category: NoteTypeCategories = NoteTypeCategories.ENCOUNTER,
    is_billable: bool = True,
) -> NoteModel:
    """A note of a ``category`` note type whose current state is ``state``."""
    note = NoteFactory.create(
        note_type_version=NoteTypeFactory.create(category=category, is_billable=is_billable)
    )
    CurrentNoteStateEvent.objects.create(note=note, state=state)
    return note


def _note_type_change_errors(note: NoteModel, note_type: NoteType) -> list[str]:
    """The messages Note.update() refuses changing ``note`` to ``note_type`` with."""
    with pytest.raises(ValidationError) as exc_info:
        Note(instance_id=str(note.id), note_type_id=str(note_type.id)).update()
    return [e["msg"] for e in exc_info.value.errors()]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "state",
    [
        NoteStates.NEW,
        NoteStates.CONVERTED,
        NoteStates.UNLOCKED,
        NoteStates.UNDELETED,
        NoteStates.PUSHED,
    ],
)
def test_note_update_changes_note_type_of_new_checked_in_unlocked_restored_or_pushed_note(
    state: NoteStates,
) -> None:
    """A new, checked-in, unlocked, restored or pushed encounter note can change type."""
    note = _note_in_state(state)
    new_type = NoteTypeFactory.create(category=NoteTypeCategories.ENCOUNTER)

    effect = Note(instance_id=str(note.id), note_type_id=str(new_type.id)).update()

    assert effect.type == EffectType.UPDATE_NOTE
    assert json.loads(effect.payload)["data"]["note_type_id"] == str(new_type.id)


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("state", "category"),
    [
        (NoteStates.LOCKED, NoteTypeCategories.ENCOUNTER),
        (NoteStates.SIGNED, NoteTypeCategories.ENCOUNTER),
        (NoteStates.DELETED, NoteTypeCategories.ENCOUNTER),
        (NoteStates.BOOKED, NoteTypeCategories.APPOINTMENT),
    ],
)
def test_note_update_refuses_note_type_change_in_other_states(
    state: NoteStates, category: NoteTypeCategories
) -> None:
    """Locked, signed and deleted notes, and booked appointments, keep their type."""
    note = _note_in_state(state, category)
    new_type = NoteTypeFactory.create(category=NoteTypeCategories.ENCOUNTER)

    assert "Only a new, checked-in, unlocked, restored or pushed note's type can be changed." in (
        _note_type_change_errors(note, new_type)
    )


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("current_category", "new_category"),
    [
        (NoteTypeCategories.INPATIENT, NoteTypeCategories.ENCOUNTER),
        (NoteTypeCategories.ENCOUNTER, NoteTypeCategories.INPATIENT),
    ],
)
def test_note_update_refuses_note_type_change_to_or_from_inpatient(
    current_category: NoteTypeCategories, new_category: NoteTypeCategories
) -> None:
    """Only an encounter note can change type, and only to another encounter type."""
    note = _note_in_state(NoteStates.NEW, current_category)
    new_type = NoteTypeFactory.create(category=new_category)

    assert _note_type_change_errors(note, new_type) == ["Only encounter notes can change type."]


@pytest.mark.django_db
def test_note_update_refuses_inactive_note_type() -> None:
    """An inactive note type can't be used."""
    note = _note_in_state(NoteStates.NEW)
    new_type = NoteTypeFactory.create(
        category=NoteTypeCategories.ENCOUNTER, is_active=False, name="Telehealth"
    )

    assert _note_type_change_errors(note, new_type) == ["The Telehealth note type is inactive."]


@pytest.mark.django_db
def test_note_update_refuses_unscheduleable_note_type_for_note_with_appointment() -> None:
    """A note with an appointment needs a scheduleable type, since the appointment takes it."""
    note = _note_in_state(NoteStates.CONVERTED)
    AppointmentFactory.create(note=note, patient=note.patient, provider=note.provider)
    new_type = NoteTypeFactory.create(
        category=NoteTypeCategories.ENCOUNTER, is_scheduleable=False, name="Telehealth"
    )

    assert _note_type_change_errors(note, new_type) == [
        (
            "The Telehealth note type isn't scheduleable, and this note has an appointment, which "
            "would take the same type."
        )
    ]


@pytest.mark.django_db
def test_note_update_allows_unscheduleable_note_type_for_note_without_appointment() -> None:
    """A note with no appointment can take an unscheduleable type."""
    note = _note_in_state(NoteStates.NEW)
    new_type = NoteTypeFactory.create(category=NoteTypeCategories.ENCOUNTER, is_scheduleable=False)

    effect = Note(instance_id=str(note.id), note_type_id=str(new_type.id)).update()

    assert effect.type == EffectType.UPDATE_NOTE


@pytest.mark.django_db
def test_note_update_refuses_the_current_note_type() -> None:
    """Sending the note's current type is refused."""
    note = _note_in_state(NoteStates.NEW)

    assert _note_type_change_errors(note, note.note_type_version) == [
        "The note already has that note type."
    ]


@pytest.mark.django_db
def test_note_update_refuses_another_version_of_the_current_note_type() -> None:
    """Another version of the note's current type is the same type."""
    note = _note_in_state(NoteStates.NEW)
    other_version = NoteTypeFactory.create(
        category=NoteTypeCategories.ENCOUNTER,
        unique_identifier=note.note_type_version.unique_identifier,
    )

    assert _note_type_change_errors(note, other_version) == ["The note already has that note type."]


@pytest.mark.django_db(transaction=True)
@pytest.mark.usefixtures("note_type_versions_share_an_id")
def test_note_update_reads_the_current_version_of_the_new_note_type() -> None:
    """An edited note type is checked against its current version, not a deprecated one."""
    note = _note_in_state(NoteStates.NEW)
    type_id = uuid4()
    NoteTypeFactory.create(
        id=type_id,
        unique_identifier=type_id,
        category=NoteTypeCategories.ENCOUNTER,
        is_active=False,
        deprecated_at=timezone.now(),
    )
    NoteTypeFactory.create(
        id=type_id, unique_identifier=type_id, category=NoteTypeCategories.ENCOUNTER
    )

    effect = Note(instance_id=str(note.id), note_type_id=str(type_id)).update()

    assert effect.type == EffectType.UPDATE_NOTE


@pytest.mark.django_db(transaction=True)
@pytest.mark.usefixtures("note_type_versions_share_an_id")
def test_note_create_reads_the_current_version_of_the_note_type() -> None:
    """The note type category is read from the type's current version."""
    type_id = uuid4()
    NoteTypeFactory.create(
        id=type_id,
        unique_identifier=type_id,
        category=NoteTypeCategories.APPOINTMENT,
        deprecated_at=timezone.now(),
    )
    NoteTypeFactory.create(
        id=type_id, unique_identifier=type_id, category=NoteTypeCategories.ENCOUNTER
    )
    note = NoteFactory.create()
    assert note.patient and note.location and note.provider

    effect = Note(
        note_type_id=str(type_id),
        datetime_of_service=datetime.datetime.now(),
        patient_id=str(note.patient.id),
        practice_location_id=str(note.location.id),
        provider_id=str(note.provider.id),
    ).create()

    assert effect.type == EffectType.CREATE_NOTE


SUBMITTED_CLAIM_QUEUES = [
    ClaimQueues.FILED_AWAITING_RESPONSE,
    ClaimQueues.REJECTED_NEEDS_REVIEW,
    ClaimQueues.ADJUDICATED_OPEN_BALANCE,
    ClaimQueues.PATIENT_BALANCE,
    ClaimQueues.ZERO_BALANCE,
]


def _billable_note_with_claim_in(queue: ClaimQueues | None) -> NoteModel:
    """A checked-in note of a billable type with a claim in ``queue`` (no claim for None)."""
    note = _note_in_state(NoteStates.CONVERTED)
    if queue is not None:
        ClaimFactory.create(
            note=note, current_queue=ClaimQueueFactory.create(queue_sort_ordering=queue)
        )
    return note


@pytest.mark.django_db
@pytest.mark.parametrize("queue", SUBMITTED_CLAIM_QUEUES)
def test_note_update_refuses_non_billable_type_once_claim_is_submitted(
    queue: ClaimQueues,
) -> None:
    """A submitted claim goes to Trash before its note can become non-billable."""
    note = _billable_note_with_claim_in(queue)
    new_type = NoteTypeFactory.create(category=NoteTypeCategories.ENCOUNTER, is_billable=False)

    assert _note_type_change_errors(note, new_type) == [
        (
            "This note's claim has already been submitted. Move the claim to Trash before changing "
            "to a non-billable note type."
        )
    ]


@pytest.mark.django_db
@pytest.mark.parametrize("queue", SUBMITTED_CLAIM_QUEUES)
def test_note_update_refuses_billable_type_once_claim_is_submitted(queue: ClaimQueues) -> None:
    """A note whose claim is submitted keeps its billable type."""
    note = _billable_note_with_claim_in(queue)
    new_type = NoteTypeFactory.create(category=NoteTypeCategories.ENCOUNTER, is_billable=True)

    assert _note_type_change_errors(note, new_type) == [
        "This note's claim has already been submitted, so its type can't be changed."
    ]


@pytest.mark.django_db
@pytest.mark.parametrize("new_type_is_billable", [True, False])
@pytest.mark.parametrize(
    "queue",
    [
        None,
        ClaimQueues.APPOINTMENT,
        ClaimQueues.NEEDS_CLINICIAN_REVIEW,
        ClaimQueues.NEEDS_CODING_REVIEW,
        ClaimQueues.QUEUED_FOR_SUBMISSION,
        ClaimQueues.TRASH,
    ],
)
def test_note_update_allows_type_change_while_claim_is_unsubmitted(
    queue: ClaimQueues | None, new_type_is_billable: bool
) -> None:
    """A claim still in review or in Trash, or no claim at all, doesn't block the change."""
    note = _billable_note_with_claim_in(queue)
    new_type = NoteTypeFactory.create(
        category=NoteTypeCategories.ENCOUNTER, is_billable=new_type_is_billable
    )

    effect = Note(instance_id=str(note.id), note_type_id=str(new_type.id)).update()

    assert effect.type == EffectType.UPDATE_NOTE


@pytest.mark.django_db
@pytest.mark.parametrize("new_type_is_billable", [True, False])
def test_note_update_allows_type_change_of_non_billable_note_with_submitted_claim(
    new_type_is_billable: bool,
) -> None:
    """The submitted-claim rule applies only to a note whose current type is billable."""
    note = _note_in_state(NoteStates.CONVERTED, is_billable=False)
    ClaimFactory.create(
        note=note,
        current_queue=ClaimQueueFactory.create(
            queue_sort_ordering=ClaimQueues.FILED_AWAITING_RESPONSE
        ),
    )
    new_type = NoteTypeFactory.create(
        category=NoteTypeCategories.ENCOUNTER, is_billable=new_type_is_billable
    )

    effect = Note(instance_id=str(note.id), note_type_id=str(new_type.id)).update()

    assert effect.type == EffectType.UPDATE_NOTE
