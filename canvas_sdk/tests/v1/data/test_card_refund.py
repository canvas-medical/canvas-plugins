from decimal import Decimal

import pytest

from canvas_sdk.test_utils.factories import (
    CardRefundFactory,
    ClaimFactory,
    PatientPostingFactory,
    PaymentCollectionFactory,
)
from canvas_sdk.v1.data import CardRefundScope, CardRefundStatus


@pytest.mark.django_db
def test_posted_whole_payment_refund_lists_the_claims_of_its_postings() -> None:
    """A whole-payment refund that posted names each claim it took money from, once."""
    first, second = ClaimFactory.create(), ClaimFactory.create()
    ClaimFactory.create()
    collection = PaymentCollectionFactory.create(total_collected=Decimal("-60.00"))
    posting = PatientPostingFactory.create(claim=first, payment_collection=collection)
    PatientPostingFactory.create(
        claim=first, claim_patient=posting.claim_patient, payment_collection=collection
    )
    PatientPostingFactory.create(claim=second, payment_collection=collection)
    refund = CardRefundFactory.create(payment_collection=collection, claim=None)

    assert set(refund.claims) == {first, second}
    assert refund.claims.count() == 2


@pytest.mark.django_db
def test_claim_refund_not_yet_posted_lists_its_claim() -> None:
    """Before the provider accepts it, a claim refund knows only its own claim."""
    claim = ClaimFactory.create()
    refund = CardRefundFactory.create(
        payment_collection=None,
        scope=CardRefundScope.CLAIM,
        claim=claim,
        status=CardRefundStatus.SUBMITTING,
    )

    assert list(refund.claims) == [claim]


@pytest.mark.django_db
def test_whole_payment_refund_not_yet_posted_lists_no_claims() -> None:
    """Before it posts, a whole-payment refund doesn't know how it splits across claims."""
    refund = CardRefundFactory.create(
        payment_collection=None, claim=None, status=CardRefundStatus.SUBMITTING
    )

    assert list(refund.claims) == []
