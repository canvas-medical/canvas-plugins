import json

import pytest
from pydantic import ValidationError

from canvas_sdk.effects import EffectType
from canvas_sdk.effects.care_team import CareTeamEffect
from canvas_sdk.test_utils.factories import PatientFactory, StaffFactory
from canvas_sdk.v1.data import Patient, Staff
from canvas_sdk.v1.data.care_team import CareTeamRole

SNOMED = "http://snomed.info/sct"
PRIMARY_CARE_PHYSICIAN = "446050000"
REGISTERED_NURSE = "224535009"
MISSING_ID = "0" * 32


@pytest.fixture
def patient() -> Patient:
    """A patient whose care team the effects change."""
    return PatientFactory.create()


@pytest.fixture
def staff() -> Staff:
    """A staff member added to or deactivated on the care team."""
    return StaffFactory.create()


@pytest.fixture
def role() -> CareTeamRole:
    """The active Primary care physician role."""
    return CareTeamRole.objects.create(
        system=SNOMED, code=PRIMARY_CARE_PHYSICIAN, display="Primary care physician", active=True
    )


@pytest.mark.django_db
def test_add_member_emits_effect(patient: Patient, staff: Staff, role: CareTeamRole) -> None:
    """A valid add emits the add effect carrying the ids, the role coding, and the lead flag."""
    effect = CareTeamEffect(patient_id=patient.id).add_member(
        staff_id=staff.id, role_system=SNOMED, role_code=PRIMARY_CARE_PHYSICIAN, lead=True
    )

    assert effect.type == EffectType.CARE_TEAM__ADD_MEMBER
    assert json.loads(effect.payload)["data"] == {
        "patient_id": patient.id,
        "staff_id": staff.id,
        "role_system": SNOMED,
        "role_code": PRIMARY_CARE_PHYSICIAN,
        "lead": True,
    }


@pytest.mark.django_db
def test_add_member_defaults_lead_false(patient: Patient, staff: Staff, role: CareTeamRole) -> None:
    """Omitting lead sends lead false."""
    effect = CareTeamEffect(patient_id=patient.id).add_member(
        staff_id=staff.id, role_system=SNOMED, role_code=PRIMARY_CARE_PHYSICIAN
    )

    assert json.loads(effect.payload)["data"]["lead"] is False


@pytest.mark.django_db
def test_add_member_ignores_inactive_duplicate_role(
    patient: Patient, staff: Staff, role: CareTeamRole
) -> None:
    """A retired role sharing the coding does not make the active one ambiguous."""
    CareTeamRole.objects.create(
        system=SNOMED, code=PRIMARY_CARE_PHYSICIAN, display="Primary care physician", active=False
    )

    effect = CareTeamEffect(patient_id=patient.id).add_member(
        staff_id=staff.id, role_system=SNOMED, role_code=PRIMARY_CARE_PHYSICIAN
    )

    assert json.loads(effect.payload)["data"]["role_code"] == PRIMARY_CARE_PHYSICIAN


@pytest.mark.django_db
def test_deactivate_member_emits_effect(patient: Patient, staff: Staff) -> None:
    """A valid deactivate emits the deactivate effect carrying only patient and staff ids."""
    effect = CareTeamEffect(patient_id=patient.id).deactivate_member(staff_id=staff.id)

    assert effect.type == EffectType.CARE_TEAM__DEACTIVATE_MEMBER
    assert json.loads(effect.payload)["data"] == {
        "patient_id": patient.id,
        "staff_id": staff.id,
    }


@pytest.mark.django_db
def test_add_member_unknown_patient(staff: Staff, role: CareTeamRole) -> None:
    """Refuse an unknown patient so the interpreter never receives a dangling reference."""
    with pytest.raises(ValidationError, match=f"Patient with id: {MISSING_ID} does not exist."):
        CareTeamEffect(patient_id=MISSING_ID).add_member(
            staff_id=staff.id, role_system=SNOMED, role_code=PRIMARY_CARE_PHYSICIAN
        )


@pytest.mark.django_db
def test_add_member_unknown_staff(patient: Patient, role: CareTeamRole) -> None:
    """Refuse an unknown staff member so the care team never references a missing user."""
    with pytest.raises(ValidationError, match=f"Staff with id: {MISSING_ID} does not exist."):
        CareTeamEffect(patient_id=patient.id).add_member(
            staff_id=MISSING_ID, role_system=SNOMED, role_code=PRIMARY_CARE_PHYSICIAN
        )


@pytest.mark.django_db
def test_add_member_unknown_role(patient: Patient, staff: Staff) -> None:
    """Refuse a coding with no role so a member is never added without a valid role."""
    with pytest.raises(
        ValidationError,
        match=f"No active CareTeamRole with system {SNOMED} and code {PRIMARY_CARE_PHYSICIAN}.",
    ):
        CareTeamEffect(patient_id=patient.id).add_member(
            staff_id=staff.id, role_system=SNOMED, role_code=PRIMARY_CARE_PHYSICIAN
        )


@pytest.mark.django_db
def test_add_member_inactive_role(patient: Patient, staff: Staff) -> None:
    """Refuse a retired role so new members cannot be assigned to it."""
    CareTeamRole.objects.create(
        system=SNOMED, code=REGISTERED_NURSE, display="Registered nurse", active=False
    )

    with pytest.raises(
        ValidationError,
        match=f"No active CareTeamRole with system {SNOMED} and code {REGISTERED_NURSE}.",
    ):
        CareTeamEffect(patient_id=patient.id).add_member(
            staff_id=staff.id, role_system=SNOMED, role_code=REGISTERED_NURSE
        )


@pytest.mark.django_db
def test_add_member_ambiguous_role(patient: Patient, staff: Staff, role: CareTeamRole) -> None:
    """Refuse a coding that matches two active roles, since home-app could not tell them apart."""
    CareTeamRole.objects.create(
        system=SNOMED, code=PRIMARY_CARE_PHYSICIAN, display="PCP", active=True
    )

    with pytest.raises(
        ValidationError,
        match=(
            f"2 active CareTeamRoles have system {SNOMED} and code {PRIMARY_CARE_PHYSICIAN}; "
            "the role is ambiguous."
        ),
    ):
        CareTeamEffect(patient_id=patient.id).add_member(
            staff_id=staff.id, role_system=SNOMED, role_code=PRIMARY_CARE_PHYSICIAN
        )


@pytest.mark.django_db
def test_deactivate_member_unknown_staff(patient: Patient) -> None:
    """Refuse deactivating an unknown staff member so the interpreter never gets a dangling id."""
    with pytest.raises(ValidationError, match=f"Staff with id: {MISSING_ID} does not exist."):
        CareTeamEffect(patient_id=patient.id).deactivate_member(staff_id=MISSING_ID)
