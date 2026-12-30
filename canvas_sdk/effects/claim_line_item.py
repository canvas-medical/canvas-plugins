from decimal import Decimal
from enum import StrEnum
from typing import Any
from uuid import UUID

from pydantic import Field
from pydantic_core import InitErrorDetails

from canvas_sdk.effects.base import EffectType, _BaseEffect
from canvas_sdk.v1.data import ClaimLineItem


class NDCMeasure(StrEnum):
    """Unit a claim counts the quantity of a drug in."""

    MILLILITER = "ML"
    UNIT = "UN"
    GRAM = "GR"
    INTERNATIONAL_UNIT = "F2"
    MILLIGRAM = "ME"


class UpdateClaimLineItem(_BaseEffect):
    """
    An Effect that updates a Claim Line Item.
    """

    class Meta:
        effect_type = EffectType.UPDATE_CLAIM_LINE_ITEM

    claim_line_item_id: str | UUID
    linked_diagnosis_codes: list[str | UUID] | None = None
    charge: float | None = None
    ndc_code: str | None = None
    ndc_dosage: Decimal | None = Field(default=None, gt=0, max_digits=15)
    ndc_measure: NDCMeasure | None = Field(default=None, strict=False)

    @property
    def values(self) -> dict[str, Any]:
        """The values for the payload."""
        v: dict[str, Any] = {}
        if self.charge is not None:
            v["charge"] = str(self.charge)
        if self.linked_diagnosis_codes is not None:
            v["linked_diagnosis_codes"] = [str(a) for a in self.linked_diagnosis_codes]
        if self.ndc_code is not None:
            v["ndc_code"] = self.ndc_code
        if self.ndc_dosage is not None:
            v["ndc_dosage"] = format(self.ndc_dosage, "f")
        if self.ndc_measure is not None:
            v["ndc_measure"] = self.ndc_measure.value
        return v

    @property
    def effect_payload(self) -> dict[str, Any]:
        """The payload of the effect."""
        return {"data": self.values, "claim_line_item_id": str(self.claim_line_item_id)}

    def _get_error_details(self, method: Any) -> list[InitErrorDetails]:
        errors = super()._get_error_details(method)

        if not (item := ClaimLineItem.objects.filter(id=self.claim_line_item_id).first()):
            errors.append(
                self._create_error_detail(
                    "value",
                    "Claim Line Item does not exist",
                    self.claim_line_item_id,
                )
            )
            return errors
        if self.linked_diagnosis_codes is not None:
            existing_diags = item.diagnosis_codes.filter(
                id__in=self.linked_diagnosis_codes
            ).values_list("id", flat=True)
            incorrect_ids = set(self.linked_diagnosis_codes) - set(existing_diags)
            if incorrect_ids:
                errors.append(
                    self._create_error_detail(
                        "value",
                        "The provided ClaimLineItemDiagnosis ids do not correspond to the claim line item",
                        incorrect_ids,
                    )
                )
        return errors


__exports__ = ("NDCMeasure", "UpdateClaimLineItem")
