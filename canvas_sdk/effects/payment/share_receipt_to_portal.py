from typing import Any
from uuid import UUID

from pydantic import Field
from pydantic_core import InitErrorDetails

from canvas_sdk.effects import EffectType, _BaseEffect
from canvas_sdk.v1.data import Receipt


class ShareReceiptToPortal(_BaseEffect):
    """Send a payment receipt to its patient's portal, where it shows in the Messaging thread.

    The patient is the receipt's payer. The receipt shows for the patient and for contacts with
    portal access who can see the patient's messages; its PDF opens for those with billing access.
    The patient, when they have a portal login of their own, gets a sign-in link at each email and
    phone that allows automated contact, and contacts with portal access who can see their messages
    get the new-message notice.

    ``message`` replaces the practice location's receipt portal message. A receipt is sent once.
    ``apply()`` refuses a receipt that doesn't exist, was already sent, or has no PDF yet; Canvas
    also refuses, and logs, one that nobody can receive. The send is recorded as made by the
    plugin.
    """

    class Meta:
        effect_type = EffectType.REVENUE__RECEIPT__SHARE_TO_PORTAL

    receipt_id: UUID = Field(strict=False)
    message: str | None = None

    def _get_error_details(self, method: Any) -> list[InitErrorDetails]:
        errors = super()._get_error_details(method)
        receipt = Receipt.objects.filter(id=self.receipt_id).values("shared_at", "receipt").first()
        if receipt is None:
            errors.append(
                self._create_error_detail(
                    "receipt_id",
                    f"Receipt with id: {self.receipt_id} does not exist.",
                    self.receipt_id,
                )
            )
        elif receipt["shared_at"] is not None:
            errors.append(
                self._create_error_detail(
                    "receipt_id",
                    f"Receipt with id: {self.receipt_id} was already sent to the patient portal.",
                    self.receipt_id,
                )
            )
        elif not receipt["receipt"]:
            errors.append(
                self._create_error_detail(
                    "receipt_id",
                    f"Receipt with id: {self.receipt_id} has no PDF yet.",
                    self.receipt_id,
                )
            )
        return errors

    @property
    def values(self) -> dict[str, Any]:
        """Return the values of the ShareReceiptToPortal effect."""
        return {"receipt_id": str(self.receipt_id), "message": self.message}


__exports__ = ("ShareReceiptToPortal",)
