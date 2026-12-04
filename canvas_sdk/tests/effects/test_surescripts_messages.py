import json

import pytest
from pydantic import ValidationError

from canvas_sdk.effects import EffectType
from canvas_sdk.effects.surescripts.surescripts_messages import (
    MAX_FORMULARY_MEDICATIONS,
    FormularyMedication,
    SendSurescriptsBenefitsRequestEffect,
    SendSurescriptsEligibilityRequestEffect,
    SendSurescriptsFormularyRequestEffect,
)


def test_send_eligibility_effect_includes_correlation_id_in_payload() -> None:
    """The effect serializes correlation_id alongside patient/staff IDs."""
    effect = SendSurescriptsEligibilityRequestEffect(
        patient_id="patient-key-1",
        staff_id="staff-key-1",
        correlation_id="abc-123",
    )

    applied = effect.apply()
    payload = json.loads(applied.payload)

    assert payload == {
        "patient_id": "patient-key-1",
        "staff_id": "staff-key-1",
        "correlation_id": "abc-123",
    }


def test_send_eligibility_effect_auto_generates_correlation_id() -> None:
    """When the caller doesn't pass a correlation_id, the effect generates one."""
    effect = SendSurescriptsEligibilityRequestEffect(
        patient_id="patient-key-1",
        staff_id="staff-key-1",
    )

    assert effect.correlation_id
    assert isinstance(effect.correlation_id, str)
    assert len(effect.correlation_id) >= 16  # uuid4().hex is 32 chars

    payload = json.loads(effect.apply().payload)
    assert payload["correlation_id"] == effect.correlation_id


def test_send_eligibility_effect_auto_generated_ids_are_unique() -> None:
    """Two effects constructed without explicit IDs get distinct correlation_ids."""
    a = SendSurescriptsEligibilityRequestEffect(patient_id="p", staff_id="s")
    b = SendSurescriptsEligibilityRequestEffect(patient_id="p", staff_id="s")

    assert a.correlation_id != b.correlation_id


def test_send_benefits_effect_includes_correlation_id_in_payload() -> None:
    """The effect serializes correlation_id alongside the benefits request fields."""
    effect = SendSurescriptsBenefitsRequestEffect(
        patient_id="patient-key-1",
        staff_id="staff-key-1",
        medication_description="Lipitor 10 mg tablet",
        medication_ndc="00071015523",
        plan="Acme PBM",
        correlation_id="abc-123",
    )

    applied = effect.apply()
    payload = json.loads(applied.payload)

    assert payload == {
        "patient_id": "patient-key-1",
        "staff_id": "staff-key-1",
        "medication_description": "Lipitor 10 mg tablet",
        "medication_ndc": "00071015523",
        "plan": "Acme PBM",
        "correlation_id": "abc-123",
    }


def test_send_benefits_effect_auto_generates_correlation_id() -> None:
    """When the caller doesn't pass a correlation_id, the effect generates one."""
    effect = SendSurescriptsBenefitsRequestEffect(
        patient_id="patient-key-1",
        staff_id="staff-key-1",
        medication_description="Lipitor 10 mg tablet",
        medication_ndc="00071015523",
        plan="Acme PBM",
    )

    assert effect.correlation_id
    assert isinstance(effect.correlation_id, str)
    assert len(effect.correlation_id) >= 16  # uuid4().hex is 32 chars

    payload = json.loads(effect.apply().payload)
    assert payload["correlation_id"] == effect.correlation_id


def test_send_benefits_effect_auto_generated_ids_are_unique() -> None:
    """Two effects constructed without explicit IDs get distinct correlation_ids."""
    a = SendSurescriptsBenefitsRequestEffect(
        patient_id="p", staff_id="s", medication_description="d", medication_ndc="n", plan="pl"
    )
    b = SendSurescriptsBenefitsRequestEffect(
        patient_id="p", staff_id="s", medication_description="d", medication_ndc="n", plan="pl"
    )

    assert a.correlation_id != b.correlation_id


def test_send_formulary_effect_payload() -> None:
    """The effect serializes every medication alongside the patient, staff, and plan."""
    effect = SendSurescriptsFormularyRequestEffect(
        patient_id="patient-key-1",
        staff_id="staff-key-1",
        plan="Acme PBM",
        medications=[
            FormularyMedication(ndc="00071015523", description="Lipitor 10 mg tablet"),
            FormularyMedication(ndc="00093505698", description="Atorvastatin 10 mg tablet"),
        ],
        correlation_id="abc-123",
    )

    applied = effect.apply()

    assert applied.type == EffectType.SEND_SURESCRIPTS_FORMULARY_REQUEST
    assert json.loads(applied.payload) == {
        "patient_id": "patient-key-1",
        "staff_id": "staff-key-1",
        "plan": "Acme PBM",
        "medications": [
            {"ndc": "00071015523", "description": "Lipitor 10 mg tablet"},
            {"ndc": "00093505698", "description": "Atorvastatin 10 mg tablet"},
        ],
        "correlation_id": "abc-123",
    }


@pytest.mark.parametrize("count", [0, MAX_FORMULARY_MEDICATIONS + 1])
def test_send_formulary_effect_rejects_medication_count(count: int) -> None:
    """The effect needs at least one medication and accepts at most the documented maximum."""
    with pytest.raises(ValidationError):
        SendSurescriptsFormularyRequestEffect(
            patient_id="p",
            staff_id="s",
            plan="pl",
            medications=[FormularyMedication(ndc=str(i), description="d") for i in range(count)],
        )


def test_send_formulary_effect_accepts_maximum_medications() -> None:
    """Exactly the maximum number of medications is allowed."""
    effect = SendSurescriptsFormularyRequestEffect(
        patient_id="p",
        staff_id="s",
        plan="pl",
        medications=[
            FormularyMedication(ndc=str(i), description="d")
            for i in range(MAX_FORMULARY_MEDICATIONS)
        ],
    )

    assert len(json.loads(effect.apply().payload)["medications"]) == MAX_FORMULARY_MEDICATIONS


@pytest.mark.parametrize(
    ("patient_id", "staff_id", "plan", "missing"),
    [
        (None, "s", "pl", "patient_id"),
        ("p", None, "pl", "staff_id"),
        ("p", "s", None, "plan"),
    ],
)
def test_send_formulary_effect_requires_fields_to_apply(
    patient_id: str | None,
    staff_id: str | None,
    plan: str | None,
    missing: str,
) -> None:
    """Patient, staff, and plan are required to apply the effect."""
    effect = SendSurescriptsFormularyRequestEffect(
        patient_id=patient_id,
        staff_id=staff_id,
        plan=plan,
        medications=[FormularyMedication(ndc="n", description="d")],
    )

    with pytest.raises(ValidationError, match=missing):
        effect.apply()


def test_formulary_medication_rejects_blank_ndc() -> None:
    """A medication needs a non-empty NDC."""
    with pytest.raises(ValidationError):
        FormularyMedication(ndc="", description="d")
