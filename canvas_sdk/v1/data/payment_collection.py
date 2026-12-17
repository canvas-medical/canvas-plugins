from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.db.models import QuerySet

from canvas_sdk.v1.data.base import (
    AuditedModel,
    BaseModelManager,
    IdentifiableModel,
    TimestampedModel,
)
from canvas_sdk.v1.data.claim import Claim


class PostingMethods(models.TextChoices):
    """PostingMethods."""

    CASH = "cash", "Cash"
    CHECK = "check", "Check"
    CARD = "card", "Card"
    OTHER = "other", "Other"


class PaymentCollection(TimestampedModel, IdentifiableModel):
    """Stores the total collected amount and the payment method."""

    class Meta:
        db_table = "canvas_sdk_data_quality_and_revenue_paymentcollection_001"

    objects = BaseModelManager()

    deleted = models.BooleanField(default=False)

    total_collected = models.DecimalField(max_digits=8, decimal_places=2)
    method = models.CharField(choices=PostingMethods.choices, max_length=10)

    check_number = models.CharField(max_length=250, null=True, blank=True)
    check_date = models.DateField(null=True)
    deposit_date = models.DateField(null=True)

    description = models.TextField()


class CreditCardChargeState(models.TextChoices):
    """CreditCardChargeState."""

    PENDING = "Pending", "Pending"
    CHARGED = "Charged", "Charged"
    SUCCESSFUL = "Successful", "Successful"
    FAILED = "Failed", "Failed"


class CreditCardCharge(AuditedModel, IdentifiableModel):
    """A card charge made through a payment provider for a payment collection."""

    class Meta:
        db_table = "canvas_sdk_data_quality_and_revenue_creditcardcharge_001"

    objects = BaseModelManager()

    # Every charge has an originator, unlike the optional one on AuditedModel.
    originator = models.ForeignKey("v1.CanvasUser", on_delete=models.DO_NOTHING, related_name="+")
    editors = ArrayField(models.IntegerField(), null=True, blank=True)
    payment_collection = models.ForeignKey(
        PaymentCollection, on_delete=models.DO_NOTHING, related_name="credit_card_charges"
    )
    payment_method = models.ForeignKey(
        "v1.PaymentCard",
        on_delete=models.DO_NOTHING,
        related_name="credit_card_charges",
        null=True,
    )
    state = models.CharField(
        max_length=50, choices=CreditCardChargeState.choices, default=CreditCardChargeState.PENDING
    )
    provider = models.CharField(max_length=255, default="stripe")
    # Blank on charges made before Canvas saved the card, until a refund window reads it.
    card_brand = models.CharField(max_length=50, blank=True, default="")
    card_last4 = models.CharField(max_length=4, blank=True, default="")


class CardRefundStatus(models.TextChoices):
    """Where a card refund stands with its payment provider."""

    SUBMITTING = "submitting", "Submitting"
    PENDING = "pending", "Pending"
    SUCCEEDED = "succeeded", "Succeeded"
    FAILED = "failed", "Failed"
    CANCELED = "canceled", "Canceled"


class CardRefundScope(models.TextChoices):
    """What a card refund covers: one claim the charge paid, or the whole payment."""

    CLAIM = "claim", "Claim"
    WHOLE_PAYMENT = "whole_payment", "Whole payment"


class CardRefund(AuditedModel, IdentifiableModel):
    """A refund of a card charge, sent to the charge's payment provider.

    ``payment_collection`` is the refund's own negative collection, holding its postings and
    receipt once the provider accepts the refund. ``originator`` is who started the refund:
    Canvas when a plugin refunded with no person behind it, with ``plugin_name`` naming the
    plugin.
    """

    class Meta:
        db_table = "canvas_sdk_data_quality_and_revenue_cardrefund_001"

    objects = BaseModelManager()

    # Every refund has an originator, unlike the optional one on AuditedModel.
    originator = models.ForeignKey("v1.CanvasUser", on_delete=models.DO_NOTHING, related_name="+")
    credit_card_charge = models.ForeignKey(
        CreditCardCharge, on_delete=models.DO_NOTHING, related_name="refunds"
    )
    payment_collection = models.OneToOneField(
        PaymentCollection, on_delete=models.DO_NOTHING, related_name="card_refund", null=True
    )
    scope = models.CharField(max_length=20, choices=CardRefundScope.choices)
    claim = models.ForeignKey(
        "v1.Claim", on_delete=models.DO_NOTHING, related_name="card_refunds", null=True
    )
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    reason = models.CharField(max_length=30)
    note = models.CharField(max_length=500, blank=True, default="")
    status = models.CharField(
        max_length=20, choices=CardRefundStatus.choices, default=CardRefundStatus.SUBMITTING
    )
    provider = models.CharField(max_length=255)
    failure_reason = models.TextField(blank=True, default="")
    plugin_name = models.CharField(max_length=255, null=True, blank=True)
    succeeded_at = models.DateTimeField(null=True)

    @property
    def claims(self) -> QuerySet[Claim]:
        """The claims the refund took money back from.

        Once posted, the claims of the refund's own postings, including postings a later reversal
        entered in error. Before that, the claim of a claim refund, and none for a whole-payment
        refund.
        """
        if self.payment_collection_id is not None:
            return Claim.objects.filter(
                postings__payment_collection_id=self.payment_collection_id
            ).distinct()
        if self.claim_id is not None:
            return Claim.objects.filter(dbid=self.claim_id)
        return Claim.objects.none()


__exports__ = (
    "CardRefund",
    "CardRefundScope",
    "CardRefundStatus",
    "CreditCardCharge",
    "CreditCardChargeState",
    "PaymentCollection",
    "PostingMethods",
)
