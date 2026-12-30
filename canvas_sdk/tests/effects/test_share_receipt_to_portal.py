import json

import pytest
from django.utils import timezone
from pydantic import ValidationError

from canvas_sdk.effects import EffectType
from canvas_sdk.effects.payment import ShareReceiptToPortal
from canvas_sdk.test_utils.factories import ReceiptFactory


@pytest.mark.django_db
def test_a_receipt_with_a_pdf_is_sent_with_its_message() -> None:
    """The effect carries the receipt id and the message that replaces the location's."""
    receipt = ReceiptFactory.create(receipt="receipts/1.pdf")

    applied = ShareReceiptToPortal(receipt_id=receipt.id, message="Thanks!").apply()

    assert applied.type == EffectType.REVENUE__RECEIPT__SHARE_TO_PORTAL
    assert json.loads(applied.payload)["data"] == {
        "receipt_id": str(receipt.id),
        "message": "Thanks!",
    }


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("fields", "reason"),
    [
        ({"receipt": "receipts/1.pdf", "shared_at": timezone.now()}, "was already sent"),
        ({"receipt": None}, "has no PDF yet"),
    ],
    ids=["already-sent", "no-pdf"],
)
def test_a_receipt_that_cant_be_sent_is_refused(fields: dict, reason: str) -> None:
    """A receipt already sent, or without its PDF, is refused before anything is sent."""
    receipt = ReceiptFactory.create(**fields)

    with pytest.raises(ValidationError, match=reason):
        ShareReceiptToPortal(receipt_id=receipt.id).apply()


@pytest.mark.django_db
def test_a_receipt_that_doesnt_exist_is_refused() -> None:
    """An unknown receipt id is refused."""
    with pytest.raises(ValidationError, match="does not exist"):
        ShareReceiptToPortal(receipt_id="00000000-0000-0000-0000-000000000000").apply()  # type: ignore[arg-type]
