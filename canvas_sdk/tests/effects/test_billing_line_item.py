import json
from typing import Any
from uuid import UUID

import pytest
from pydantic import ValidationError

from canvas_sdk.effects.billing_line_item import AddBillingLineItem

ROW_ID = "0f8fad5b-d9cb-469f-a165-70867728950e"


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ({}, {}),
        ({"charge_description_id": ROW_ID}, {"charge_description_id": ROW_ID}),
        ({"charge_description_id": UUID(ROW_ID)}, {"charge_description_id": ROW_ID}),
    ],
)
def test_fee_schedule_row_is_sent_only_when_given(
    values: dict[str, Any], expected: dict[str, str]
) -> None:
    """The row can be a UUID or its text, and is left out of the payload when not given."""
    effect = AddBillingLineItem(note_id="note-id", cpt="90715", **values).apply()

    assert (
        json.loads(effect.payload)["data"]
        == {"cpt": "90715", "units": 1, "assessment_ids": [], "modifiers": []} | expected
    )


@pytest.mark.parametrize("row_id", ["", "123", 123])
def test_fee_schedule_row_must_be_a_uuid(row_id: Any) -> None:
    """An id that isn't a UUID is refused in the plugin."""
    with pytest.raises(ValidationError, match="charge_description_id"):
        AddBillingLineItem(note_id="note-id", cpt="90715", charge_description_id=row_id)
