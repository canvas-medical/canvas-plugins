from typing import Any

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
        patient_id (str): The unique identifier of the patient whose care team is changed.

    Example:
        effect = CareTeamEffect(patient_id="5350cd20de8a470aa570a852859ac87e").add_member(
            staff_id="4150cd20de8a470aa570a852859ac87e",
            role_system="http://snomed.info/sct",
            role_code="446050000",
            lead=True,
        )
    """

    patient_id: str

    def add_member(
        self,
        staff_id: str,
        role_system: str,
        role_code: str,
        lead: bool = False,
    ) -> Effect:
        """Add a staff member to the patient's care team with the given role.

        Canvas refuses the add when the staff member is already an active member of the
        patient's care team, or when another active member holds the role.

        Args:
            staff_id (str): The staff member's id.
            role_system (str): The care team role's coding system.
            role_code (str): The care team role's code; exactly one active role must have this
                system and code.
            lead (bool): Whether the member becomes the care team lead, replacing the current one.

        Returns:
            Effect: The effect that adds the member.
        """
        return _AddCareTeamMember(
            patient_id=self.patient_id,
            staff_id=staff_id,
            role_system=role_system,
            role_code=role_code,
            lead=lead,
        ).apply()

    def deactivate_member(self, staff_id: str) -> Effect:
        """Deactivate a staff member on the patient's care team.

        Args:
            staff_id (str): The id of a staff member with an active membership.

        Returns:
            Effect: The effect that deactivates the member.
        """
        return _DeactivateCareTeamMember(patient_id=self.patient_id, staff_id=staff_id).apply()


class _CareTeamMemberBase(_BaseEffect):
    """Base class for managing care team members."""

    patient_id: str
    staff_id: str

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
        return {"patient_id": self.patient_id, "staff_id": self.staff_id}


class _AddCareTeamMember(_CareTeamMemberBase):
    """Effect to add a member to a patient's care team."""

    role_system: str
    role_code: str
    lead: bool = False

    class Meta:
        effect_type = EffectType.CARE_TEAM__ADD_MEMBER

    def _get_error_details(self, method: Any) -> list[InitErrorDetails]:
        errors = super()._get_error_details(method)

        role_count = CareTeamRole.objects.filter(
            system=self.role_system, code=self.role_code, active=True
        ).count()
        if role_count == 0:
            errors.append(
                self._create_error_detail(
                    "role_code",
                    f"No active CareTeamRole with system {self.role_system} "
                    f"and code {self.role_code}.",
                    self.role_code,
                )
            )
        elif role_count > 1:
            errors.append(
                self._create_error_detail(
                    "role_code",
                    f"{role_count} active CareTeamRoles have system {self.role_system} "
                    f"and code {self.role_code}; the role is ambiguous.",
                    self.role_code,
                )
            )

        return errors

    @property
    def values(self) -> dict[str, Any]:
        """The effect's serializable data."""
        return {
            **super().values,
            "role_system": self.role_system,
            "role_code": self.role_code,
            "lead": self.lead,
        }


class _DeactivateCareTeamMember(_CareTeamMemberBase):
    """Effect to deactivate a member of a patient's care team."""

    class Meta:
        effect_type = EffectType.CARE_TEAM__DEACTIVATE_MEMBER


__exports__ = ("CareTeamEffect",)
