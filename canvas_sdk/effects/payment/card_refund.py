from decimal import Decimal
from enum import StrEnum
from typing import Any
from uuid import UUID

from pydantic import Field
from pydantic_core import InitErrorDetails

from canvas_sdk.effects import EffectType, _BaseEffect
from canvas_sdk.v1.data import Claim, CreditCardCharge


class RefundReason(StrEnum):
    """Why a card payment is refunded. Canvas maps each to the payment provider's own reason."""

    REQUESTED_BY_PATIENT = "requested_by_patient"
    DUPLICATE = "duplicate"
    FRAUDULENT = "fraudulent"


class RefundCardPayment(_BaseEffect):
    """Refund a card payment, or the part of it on one claim, to the card it was charged on.

    Canvas applies the same rules as the Refund to card window: it refuses a refund larger than
    what's left on the claim or payment, a whole-payment refund of a payment that also paid
    insurance, a refund while another one on the payment is in progress, and a note holding a
    card number. A refund that leaves the patient owing on a claim needs
    ``acknowledge_patient_owes``.

    * No ``claim_id`` refunds the whole payment; with ``claim_id`` only that claim's part.
    * No ``amount`` refunds everything left; ``amount`` is a decimal dollar amount
      (e.g. ``Decimal("20.00")``).

    The effect's actor is recorded as who started the refund and needs the permission to take
    payments; a patient is refused. With no person behind it (a scheduled task or an event), the
    refund is made as Canvas and records the plugin.

    An ``idempotency_key`` is required. Reusing it returns the same refund rather than refunding
    twice, so keep it **stable across retries of the same logical refund**: generate it
    deterministically (e.g. ``uuid.uuid5(namespace, f"claim-{id}-refund")``) or persist a
    ``uuid4`` before emitting.

    The outcome comes back as a ``REVENUE__CARD_PAYMENT__REFUND_RESPONSE`` event carrying the
    same key. Every refund, from Canvas or a plugin, also sends ``REVENUE__CARD_REFUND__CREATED``,
    and ``REVENUE__CARD_REFUND__UPDATED`` when its status changes later.
    """

    class Meta:
        effect_type = EffectType.REVENUE__CARD_PAYMENT__REFUND

    credit_card_charge_id: UUID = Field(strict=False)
    idempotency_key: UUID = Field(strict=False)
    claim_id: UUID | None = Field(default=None, strict=False)
    amount: Decimal | None = Field(default=None, gt=0, decimal_places=2)
    reason: RefundReason = RefundReason.REQUESTED_BY_PATIENT
    note: str | None = Field(default=None, max_length=500)
    acknowledge_patient_owes: bool = False

    def _get_error_details(self, method: Any) -> list[InitErrorDetails]:
        errors = super()._get_error_details(method)

        # Which providers can refund is decided in Canvas, so another provider needs no SDK
        # release.
        if not CreditCardCharge.objects.filter(id=self.credit_card_charge_id).exists():
            errors.append(
                self._create_error_detail(
                    "credit_card_charge_id",
                    f"Credit card charge with id: {self.credit_card_charge_id} does not exist.",
                    self.credit_card_charge_id,
                )
            )

        if self.claim_id and not Claim.objects.filter(id=self.claim_id).exists():
            errors.append(
                self._create_error_detail(
                    "claim_id",
                    f"Claim with id: {self.claim_id} does not exist.",
                    self.claim_id,
                )
            )

        return errors

    @property
    def values(self) -> dict[str, Any]:
        """Return the values of the RefundCardPayment effect."""
        return {
            "credit_card_charge_id": str(self.credit_card_charge_id),
            "idempotency_key": str(self.idempotency_key),
            "claim_id": str(self.claim_id) if self.claim_id else None,
            "amount": str(self.amount) if self.amount is not None else None,
            "reason": self.reason.value,
            "note": self.note,
            "acknowledge_patient_owes": self.acknowledge_patient_owes,
        }


__exports__ = ("RefundCardPayment", "RefundReason")
