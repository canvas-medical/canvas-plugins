import json
from unittest.mock import MagicMock, patch
from uuid import UUID

import pytest
from pydantic import ValidationError

from canvas_sdk.effects import EffectType
from canvas_sdk.effects.care_team import CareTeamEffect

MOCK_PATIENT = "canvas_sdk.effects.care_team.Patient.objects"
MOCK_STAFF = "canvas_sdk.effects.care_team.Staff.objects"
MOCK_ROLE = "canvas_sdk.effects.care_team.CareTeamRole.objects"

PATIENT_ID = "5350cd20de8a470aa570a852859ac87e"
STAFF_ID = "4150cd20de8a470aa570a852859ac87e"
ROLE_ID = 7


def _mock_exists(mock: MagicMock, exists: bool = True) -> None:
    mock.filter.return_value.exists.return_value = exists


def _mock_role(mock: MagicMock, exists: bool = True, active: bool = True) -> None:
    """Make the role lookup return the role's active flag, or None when the role is missing."""
    mock.filter.return_value.values_list.return_value.first.return_value = (
        active if exists else None
    )


@patch(MOCK_ROLE)
@patch(MOCK_STAFF)
@patch(MOCK_PATIENT)
def test_add_member_emits_effect(
    mock_patient: MagicMock, mock_staff: MagicMock, mock_role: MagicMock
) -> None:
    """A valid add emits the add effect with the four fields in the payload."""
    _mock_exists(mock_patient)
    _mock_exists(mock_staff)
    _mock_role(mock_role)

    effect = CareTeamEffect(patient_id=PATIENT_ID).add_member(
        staff_id=STAFF_ID, role_id=ROLE_ID, lead=True
    )

    assert effect.type == EffectType.CARE_TEAM__ADD_MEMBER
    assert json.loads(effect.payload)["data"] == {
        "patient_id": PATIENT_ID,
        "staff_id": STAFF_ID,
        "role_id": 7,
        "lead": True,
    }


@patch(MOCK_ROLE)
@patch(MOCK_STAFF)
@patch(MOCK_PATIENT)
def test_add_member_uuid_ids_emit_undashed_keys(
    mock_patient: MagicMock, mock_staff: MagicMock, mock_role: MagicMock
) -> None:
    """UUID ids are sent as 32-character undashed keys and looked up by that same key."""
    _mock_exists(mock_patient)
    _mock_exists(mock_staff)
    _mock_role(mock_role)

    effect = CareTeamEffect(patient_id=UUID(PATIENT_ID)).add_member(
        staff_id=UUID(STAFF_ID), role_id=ROLE_ID
    )

    data = json.loads(effect.payload)["data"]
    assert data["patient_id"] == PATIENT_ID
    assert data["staff_id"] == STAFF_ID
    mock_patient.filter.assert_called_with(id=PATIENT_ID)
    mock_staff.filter.assert_called_with(id=STAFF_ID)


@patch(MOCK_STAFF)
@patch(MOCK_PATIENT)
def test_deactivate_member_uuid_ids_emit_undashed_keys(
    mock_patient: MagicMock, mock_staff: MagicMock
) -> None:
    """UUID ids on deactivate are sent as 32-character undashed keys."""
    _mock_exists(mock_patient)
    _mock_exists(mock_staff)

    effect = CareTeamEffect(patient_id=UUID(PATIENT_ID)).deactivate_member(staff_id=UUID(STAFF_ID))

    assert json.loads(effect.payload)["data"] == {
        "patient_id": PATIENT_ID,
        "staff_id": STAFF_ID,
    }


@patch(MOCK_ROLE)
@patch(MOCK_STAFF)
@patch(MOCK_PATIENT)
def test_add_member_defaults_lead_false(
    mock_patient: MagicMock, mock_staff: MagicMock, mock_role: MagicMock
) -> None:
    """Omitting lead sends lead false."""
    _mock_exists(mock_patient)
    _mock_exists(mock_staff)
    _mock_role(mock_role)

    effect = CareTeamEffect(patient_id=PATIENT_ID).add_member(staff_id=STAFF_ID, role_id=ROLE_ID)

    assert json.loads(effect.payload)["data"]["lead"] is False


@patch(MOCK_STAFF)
@patch(MOCK_PATIENT)
def test_deactivate_member_emits_effect(mock_patient: MagicMock, mock_staff: MagicMock) -> None:
    """A valid deactivate emits the deactivate effect carrying only patient and staff ids."""
    _mock_exists(mock_patient)
    _mock_exists(mock_staff)

    effect = CareTeamEffect(patient_id=PATIENT_ID).deactivate_member(staff_id=STAFF_ID)

    assert effect.type == EffectType.CARE_TEAM__DEACTIVATE_MEMBER
    assert json.loads(effect.payload)["data"] == {
        "patient_id": PATIENT_ID,
        "staff_id": STAFF_ID,
    }


@patch(MOCK_ROLE)
@patch(MOCK_STAFF)
@patch(MOCK_PATIENT)
def test_add_member_unknown_patient(
    mock_patient: MagicMock, mock_staff: MagicMock, mock_role: MagicMock
) -> None:
    """Refuse an unknown patient so the interpreter never receives a dangling reference."""
    _mock_exists(mock_patient, False)
    _mock_exists(mock_staff)
    _mock_role(mock_role)

    with pytest.raises(ValidationError, match=f"Patient with id: {PATIENT_ID} does not exist."):
        CareTeamEffect(patient_id=PATIENT_ID).add_member(staff_id=STAFF_ID, role_id=ROLE_ID)


@patch(MOCK_ROLE)
@patch(MOCK_STAFF)
@patch(MOCK_PATIENT)
def test_add_member_unknown_staff(
    mock_patient: MagicMock, mock_staff: MagicMock, mock_role: MagicMock
) -> None:
    """Refuse an unknown staff member so the care team never references a missing user."""
    _mock_exists(mock_patient)
    _mock_exists(mock_staff, False)
    _mock_role(mock_role)

    with pytest.raises(ValidationError, match=f"Staff with id: {STAFF_ID} does not exist."):
        CareTeamEffect(patient_id=PATIENT_ID).add_member(staff_id=STAFF_ID, role_id=ROLE_ID)


@patch(MOCK_ROLE)
@patch(MOCK_STAFF)
@patch(MOCK_PATIENT)
def test_add_member_unknown_role(
    mock_patient: MagicMock, mock_staff: MagicMock, mock_role: MagicMock
) -> None:
    """Refuse an unknown role so a member is never added without a valid role."""
    _mock_exists(mock_patient)
    _mock_exists(mock_staff)
    _mock_role(mock_role, exists=False)

    with pytest.raises(ValidationError, match="CareTeamRole with id: 7 does not exist."):
        CareTeamEffect(patient_id=PATIENT_ID).add_member(staff_id=STAFF_ID, role_id=ROLE_ID)


@patch(MOCK_ROLE)
@patch(MOCK_STAFF)
@patch(MOCK_PATIENT)
def test_add_member_inactive_role(
    mock_patient: MagicMock, mock_staff: MagicMock, mock_role: MagicMock
) -> None:
    """Refuse a retired role so new members cannot be assigned to it."""
    _mock_exists(mock_patient)
    _mock_exists(mock_staff)
    _mock_role(mock_role, active=False)

    with pytest.raises(ValidationError, match="CareTeamRole with id: 7 is not active."):
        CareTeamEffect(patient_id=PATIENT_ID).add_member(staff_id=STAFF_ID, role_id=ROLE_ID)


@patch(MOCK_STAFF)
@patch(MOCK_PATIENT)
def test_deactivate_member_unknown_staff(mock_patient: MagicMock, mock_staff: MagicMock) -> None:
    """Refuse deactivating an unknown staff member so the interpreter never gets a dangling id."""
    _mock_exists(mock_patient)
    _mock_exists(mock_staff, False)

    with pytest.raises(ValidationError, match=f"Staff with id: {STAFF_ID} does not exist."):
        CareTeamEffect(patient_id=PATIENT_ID).deactivate_member(staff_id=STAFF_ID)
