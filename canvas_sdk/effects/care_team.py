from typing import Any
from uuid import UUID

from pydantic import field_validator
from pydantic_core import InitErrorDetails

from canvas_sdk.base import Model
from canvas_sdk.effects import Effect
from canvas_sdk.effects.base import EffectType, _BaseEffect
from canvas_sdk.v1.data import Patient, Staff
from canvas_sdk.v1.data.care_team import CareTeamRole


class CareTeamEffect(Model):
    """
    Effect for performing actions on a patient's care team.

    Attributes:
        patient_id (UUID | str): The unique identifier of the patient whose care team is changed.

    Example:
        role = CareTeamRole.objects.get(code="446050000", system="http://snomed.info/sct")
        effect = CareTeamEffect(patient_id="5350cd20de8a470aa570a852859ac87e").add_member(
            staff_id="4150cd20de8a470aa570a852859ac87e",
            role_id=role.dbid,
            lead=True,
        )
    """

    patient_id: UUID | str

    def add_member(self, staff_id: UUID | str, role_id: int, lead: bool = False) -> Effect:
        """Add a staff member to the patient's care team with the given role.

        Args:
            staff_id (UUID | str): The staff member's id.
            role_id (int): The care team role's `dbid`; the role must be active.
            lead (bool): Whether the member becomes the care team lead, replacing the current one.

        Returns:
            Effect: The effect that adds the member.
        """
        return _AddCareTeamMember(
            patient_id=self.patient_id, staff_id=staff_id, role_id=role_id, lead=lead
        ).apply()

    def deactivate_member(self, staff_id: UUID | str) -> Effect:
        """Deactivate a staff member on the patient's care team.

        Args:
            staff_id (UUID | str): The id of a staff member with an active membership.

        Returns:
            Effect: The effect that deactivates the member.
        """
        return _DeactivateCareTeamMember(patient_id=self.patient_id, staff_id=staff_id).apply()


class _CareTeamMemberBase(_BaseEffect):
    """Base class for managing care team members."""

    patient_id: UUID | str
    staff_id: UUID | str

    @field_validator("patient_id", "staff_id", mode="before")
    @classmethod
    def _normalize_id(cls, value: UUID | str) -> str:
        """Convert a UUID to its 32-character undashed key, leaving string ids unchanged.

        Args:
            value (UUID | str): The patient or staff id as given by the caller.

        Returns:
            str: The undashed key for a UUID, otherwise the original string.
        """
        return value.hex if isinstance(value, UUID) else value

    def _get_error_details(self, method: Any) -> list[InitErrorDetails]:
        errors = super()._get_error_details(method)

        if not Patient.objects.filter(id=self.patient_id).exists():
            errors.append(
                self._create_error_detail(
                    "patient_id",
                    f"Patient with id: {self.patient_id} does not exist.",
                    self.patient_id,
                )
            )

        if not Staff.objects.filter(id=self.staff_id).exists():
            errors.append(
                self._create_error_detail(
                    "staff_id",
                    f"Staff with id: {self.staff_id} does not exist.",
                    self.staff_id,
                )
            )

        return errors

    @property
    def values(self) -> dict[str, Any]:
        """The effect's serializable data."""
        return {"patient_id": str(self.patient_id), "staff_id": str(self.staff_id)}


class _AddCareTeamMember(_CareTeamMemberBase):
    """Effect to add a member to a patient's care team."""

    role_id: int
    lead: bool = False

    class Meta:
        effect_type = EffectType.CARE_TEAM__ADD_MEMBER

    def _get_error_details(self, method: Any) -> list[InitErrorDetails]:
        errors = super()._get_error_details(method)

        role_active = (
            CareTeamRole.objects.filter(dbid=self.role_id).values_list("active", flat=True).first()
        )
        if role_active is None:
            errors.append(
                self._create_error_detail(
                    "role_id",
                    f"CareTeamRole with id: {self.role_id} does not exist.",
                    self.role_id,
                )
            )
        elif not role_active:
            errors.append(
                self._create_error_detail(
                    "role_id",
                    f"CareTeamRole with id: {self.role_id} is not active.",
                    self.role_id,
                )
            )

        return errors

    @property
    def values(self) -> dict[str, Any]:
        """The effect's serializable data."""
        return {**super().values, "role_id": self.role_id, "lead": self.lead}


class _DeactivateCareTeamMember(_CareTeamMemberBase):
    """Effect to deactivate a member of a patient's care team."""

    class Meta:
        effect_type = EffectType.CARE_TEAM__DEACTIVATE_MEMBER


__exports__ = ("CareTeamEffect",)
