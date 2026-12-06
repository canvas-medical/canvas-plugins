import factory


class LineItemTransactionFactory(factory.django.DjangoModelFactory):
    """Shared declarations for line item transaction factories."""

    class Meta:
        abstract = True

    claim_line_item = factory.SubFactory("canvas_sdk.test_utils.factories.ClaimLineItemFactory")
    posting = factory.SubFactory(
        "canvas_sdk.test_utils.factories.CoveragePostingFactory",
        claim=factory.SelfAttribute("..claim_line_item.claim"),
    )
    # The views read billing_line_item_id through the claim line, so it is that line's charge.
    billing_line_item = factory.SelfAttribute("claim_line_item.billing_line_item")
