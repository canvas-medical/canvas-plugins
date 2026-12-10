import json
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from canvas_sdk.effects import EffectType
from canvas_sdk.effects.payment import RefundCardPayment, RefundReason
from canvas_sdk.test_utils.factories import ClaimFactory, CreditCardChargeFactory
from canvas_sdk.v1.data import CreditCardCharge


def _refund(charge_id: Any, *, idempotency_key: Any = None, **kwargs: Any) -> RefundCardPayment:
    """Build a RefundCardPayment with a fresh key, overridable per test."""
    return RefundCardPayment(
        credit_card_charge_id=charge_id,
        idempotency_key=uuid4() if idempotency_key is None else idempotency_key,
        **kwargs,
    )


@pytest.fixture
def charge(db: None) -> CreditCardCharge:
    """A card charge created in the test database."""
    return CreditCardChargeFactory.create()


@pytest.mark.django_db
def test_effect_type(charge: CreditCardCharge) -> None:
    """The applied effect carries the card payment refund effect type."""
    assert _refund(str(charge.id)).apply().type == EffectType.REVENUE__CARD_PAYMENT__REFUND


@pytest.mark.django_db
def test_whole_payment_refund_payload_defaults(charge: CreditCardCharge) -> None:
    """With no claim and no amount, the payload asks for everything left on the payment."""
    key = uuid4()
    payload = json.loads(_refund(str(charge.id), idempotency_key=key).apply().payload)

    assert payload == {
        "data": {
            "credit_card_charge_id": str(charge.id),
            "idempotency_key": str(key),
            "claim_id": None,
            "amount": None,
            "reason": "requested_by_patient",
            "note": None,
            "acknowledge_patient_owes": False,
        }
    }


@pytest.mark.django_db
def test_claim_refund_payload(charge: CreditCardCharge) -> None:
    """A claim refund serializes the claim, amount, reason, note and acknowledgement."""
    claim = ClaimFactory.create()
    data = json.loads(
        _refund(
            str(charge.id),
            claim_id=claim.id,
            amount=Decimal("20.00"),
            reason=RefundReason.DUPLICATE,
            note="Charged twice at check-in",
            acknowledge_patient_owes=True,
        )
        .apply()
        .payload
    )["data"]

    assert data["claim_id"] == str(claim.id)
    assert data["amount"] == "20.00"
    assert data["reason"] == "duplicate"
    assert data["note"] == "Charged twice at check-in"
    assert data["acknowledge_patient_owes"] is True


@pytest.mark.django_db
def test_unknown_charge_rejected() -> None:
    """Refunding a charge that does not exist raises a validation error."""
    with pytest.raises(ValidationError, match="Credit card charge with id"):
        _refund(str(uuid4())).apply()


@pytest.mark.django_db
def test_unknown_claim_rejected(charge: CreditCardCharge) -> None:
    """A claim_id that does not exist raises a validation error."""
    with pytest.raises(ValidationError, match="Claim with id"):
        _refund(str(charge.id), claim_id=uuid4()).apply()


@pytest.mark.parametrize("field", ["credit_card_charge_id", "claim_id"])
def test_ids_must_be_uuids(field: str) -> None:
    """An id that isn't a UUID, such as a dbid, is a ValidationError before any lookup."""
    ids: dict[str, Any] = {"credit_card_charge_id": str(uuid4()), "claim_id": None} | {field: "30"}
    with pytest.raises(ValidationError, match="valid UUID"):
        RefundCardPayment(idempotency_key=uuid4(), **ids)


def test_reason_must_be_a_refund_reason() -> None:
    """A reason outside RefundReason is rejected at construction."""
    with pytest.raises(ValidationError):
        _refund(str(uuid4()), reason="changed_mind")


@pytest.mark.parametrize("amount", [Decimal(0), Decimal("-1.00"), Decimal("10.005")])
def test_amount_must_be_positive_with_two_decimals(amount: Decimal) -> None:
    """A non-positive amount, or one with more than two decimals, is rejected."""
    with pytest.raises(ValidationError):
        _refund(str(uuid4()), amount=amount)


def test_note_is_capped_at_500_characters() -> None:
    """A note over 500 characters is rejected."""
    _refund(str(uuid4()), note="x" * 500)
    with pytest.raises(ValidationError):
        _refund(str(uuid4()), note="x" * 501)


def test_idempotency_key_accepts_uuid_string() -> None:
    """A UUID-parseable string is coerced to a UUID."""
    key = "12345678-1234-5678-1234-567812345678"
    assert _refund(str(uuid4()), idempotency_key=key).idempotency_key == UUID(key)


def test_idempotency_key_is_required() -> None:
    """Omitting the idempotency key is a validation error."""
    with pytest.raises(ValidationError):
        RefundCardPayment(credit_card_charge_id=uuid4())  # type: ignore[call-arg]
