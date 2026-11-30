from typing import Any
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from canvas_sdk.effects.base import EffectType, _BaseEffect


class SendSurescriptsEligibilityRequestEffect(_BaseEffect):
    """
    An Effect that will send a Surescripts eligibility request.

    A `correlation_id` is auto-generated on instantiation. Read it
    (`effect.correlation_id`) and stash it so your
    SURESCRIPTS_ELIGIBILITY_RESPONSE handler can match the response back to the
    originating request. Pass an explicit `correlation_id` if you want to
    control the value (for tests, or to thread external state through).
    """

    class Meta:
        effect_type = EffectType.SEND_SURESCRIPTS_ELIGIBILITY_REQUEST
        apply_required_fields = ("patient_id", "staff_id")

    patient_id: str | None = None
    staff_id: str | None = None
    correlation_id: str = Field(default_factory=lambda: uuid4().hex)

    @property
    def values(self) -> dict[str, Any]:
        """Eligibility Request values."""
        return {
            "patient_id": self.patient_id,
            "staff_id": self.staff_id,
            "correlation_id": self.correlation_id,
        }

    @property
    def effect_payload(self) -> dict[str, Any]:
        """Eligibility Request effect payload."""
        return self.values


class SendSurescriptsMedicationHistoryRequestEffect(_BaseEffect):
    """
    An effect that sends a Surescripts Medication History Request.
    """

    class Meta:
        effect_type = EffectType.SEND_SURESCRIPTS_MEDICATION_HISTORY_REQUEST
        apply_required_fields = ("patient_id", "staff_id")

    patient_id: str | None = None
    staff_id: str | None = None

    @property
    def values(self) -> dict[str, Any]:
        """Medication History Request values."""
        return {
            "patient_id": self.patient_id,
            "staff_id": self.staff_id,
        }

    @property
    def effect_payload(self) -> dict[str, Any]:
        """Medication History Request effect payload."""
        return self.values


class SendSurescriptsBenefitsRequestEffect(_BaseEffect):
    """
    An effect that sends a Surescripts Benefits Request.

    A `correlation_id` is auto-generated on instantiation. Read it
    (`effect.correlation_id`) and stash it so your
    SURESCRIPTS_BENEFITS_RESPONSE handler can match the response back to the
    originating request. Pass an explicit `correlation_id` if you want to
    control the value (for tests, or to thread external state through).
    """

    class Meta:
        effect_type = EffectType.SEND_SURESCRIPTS_BENEFITS_REQUEST
        apply_required_fields = (
            "patient_id",
            "staff_id",
            "medication_description",
            "medication_ndc",
            "plan",
        )

    patient_id: str | None = None
    staff_id: str | None = None
    medication_description: str | None = None
    medication_ndc: str | None = None
    plan: str | None = None
    correlation_id: str = Field(default_factory=lambda: uuid4().hex)

    @property
    def values(self) -> dict[str, Any]:
        """Benefits Request values."""
        return {
            "patient_id": self.patient_id,
            "staff_id": self.staff_id,
            "medication_description": self.medication_description,
            "medication_ndc": self.medication_ndc,
            "plan": self.plan,
            "correlation_id": self.correlation_id,
        }

    @property
    def effect_payload(self) -> dict[str, Any]:
        """Benefits Request effect payload."""
        return self.values


MAX_FORMULARY_MEDICATIONS = 100


class FormularyMedication(BaseModel):
    """One medication to check in a Surescripts formulary request."""

    model_config = ConfigDict(validate_assignment=True)

    ndc: str = Field(min_length=1)
    description: str = Field(min_length=1)


class SendSurescriptsFormularyRequestEffect(_BaseEffect):
    """
    An effect that checks the formulary status of several medications at once.

    Returns plan-level formulary status, coverage factors, and copays for each
    medication, without therapeutic alternatives. Use it before prescribing to
    screen a list of medications (active medications, a favorites list); use
    `SendSurescriptsBenefitsRequestEffect` once a single medication is chosen
    to also get its alternatives.

    Takes up to 100 medications. A `correlation_id` is auto-generated on
    instantiation; read it and stash it so your SURESCRIPTS_FORMULARY_RESPONSE
    handler can match the response back to the originating request.
    """

    class Meta:
        effect_type = EffectType.SEND_SURESCRIPTS_FORMULARY_REQUEST
        apply_required_fields = ("patient_id", "staff_id", "plan")

    patient_id: str | None = None
    staff_id: str | None = None
    plan: str | None = None
    medications: list[FormularyMedication] = Field(
        min_length=1, max_length=MAX_FORMULARY_MEDICATIONS
    )
    correlation_id: str = Field(default_factory=lambda: uuid4().hex)

    @property
    def values(self) -> dict[str, Any]:
        """Formulary Request values."""
        return {
            "patient_id": self.patient_id,
            "staff_id": self.staff_id,
            "plan": self.plan,
            "medications": [medication.model_dump() for medication in self.medications],
            "correlation_id": self.correlation_id,
        }

    @property
    def effect_payload(self) -> dict[str, Any]:
        """Formulary Request effect payload."""
        return self.values


__exports__ = (
    "FormularyMedication",
    "SendSurescriptsBenefitsRequestEffect",
    "SendSurescriptsEligibilityRequestEffect",
    "SendSurescriptsFormularyRequestEffect",
    "SendSurescriptsMedicationHistoryRequestEffect",
)
