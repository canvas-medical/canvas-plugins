from collections.abc import Generator

import pytest
from django.db import connection, models

from canvas_sdk.v1.data import NoteType


@pytest.fixture
def note_type_versions_share_an_id() -> Generator[None]:
    """Let note type versions share an id, as every version of a type does in Canvas.

    The test database keeps ids unique, so this lifts that for one test, which needs
    ``django_db(transaction=True)`` for the schema change.
    """
    unique_id = NoteType._meta.get_field("id")
    shared_id: models.UUIDField = models.UUIDField(editable=False)
    shared_id.set_attributes_from_name("id")
    shared_id.model = NoteType
    with connection.schema_editor() as editor:
        editor.alter_field(NoteType, unique_id, shared_id)
    try:
        yield
    finally:
        NoteType.objects.filter(deprecated_at__isnull=False).delete()
        with connection.schema_editor() as editor:
            editor.alter_field(NoteType, shared_id, unique_id)
