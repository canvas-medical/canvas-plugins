import pytest

from canvas_sdk.test_utils.factories import NoteFactory, NoteTypeChangeFactory, NoteTypeFactory
from canvas_sdk.v1.data import NoteTypeChange


@pytest.mark.django_db
def test_note_type_change_records_the_old_and_new_type() -> None:
    """A note lists its type changes with the types, originator and plugin that made them."""
    note = NoteFactory.create()
    old_type = note.note_type_version
    new_type = NoteTypeFactory.create()
    change = NoteTypeChangeFactory.create(
        note=note, to_note_type_version=new_type, plugin_name="note_type_probe"
    )
    NoteTypeChangeFactory.create()

    fetched = NoteTypeChange.objects.get(note=note)

    assert fetched.id == change.id
    assert fetched.from_note_type_version == old_type
    assert fetched.to_note_type_version == new_type
    assert fetched.originator == note.originator
    assert fetched.plugin_name == "note_type_probe"
    assert fetched.created is not None
    assert fetched.modified is not None
    assert list(note.note_type_changes.all()) == [fetched]
