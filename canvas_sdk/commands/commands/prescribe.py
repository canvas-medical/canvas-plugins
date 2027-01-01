import json
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import Field, conlist
from pydantic_core import InitErrorDetails

from canvas_sdk.commands.base import _ReviewableCommandMixin, _SendableCommandMixin
from canvas_sdk.commands.commands.assessment_link import _AssessmentLinkedCommand
from canvas_sdk.commands.constants import ClinicalQuantity, CodeSystems, Coding
from canvas_sdk.effects import Effect
from canvas_sdk.effects.compound_medications.compound_medication import (
    CompoundMedication as CompoundMedicationEffect,
)
from canvas_sdk.v1.data import PracticeLocation
from canvas_sdk.v1.data.compound_medication import CompoundMedication as CompoundMedicationModel

_SIG_MAX_LENGTH = 1000
_NOTE_TO_PHARMACIST_MAX_LENGTH = 210
_REFILLS_MIN = 0
_REFILLS_MAX = 99


@dataclass
class CompoundMedicationData:
    """Data for creating a compound medication inline within a prescription."""

    formulation: str
    potency_unit_code: str
    controlled_substance: str
    controlled_substance_ndc: str = ""
    active: bool = True

    def to_dict(self) -> dict[str, Any]:
        """Convert dataclass to dictionary, excluding None values."""
        return {
            "formulation": self.formulation,
            "potency_unit_code": self.potency_unit_code,
            "controlled_substance": self.controlled_substance,
            "controlled_substance_ndc": self.controlled_substance_ndc,
            "active": self.active,
        }


class PrescribeCommand(_ReviewableCommandMixin, _SendableCommandMixin, _AssessmentLinkedCommand):
    """A class for managing a Prescribe command within a specific note."""

    class Meta:
        key = "prescribe"

    class Substitutions(Enum):
        ALLOWED = "allowed"
        NOT_ALLOWED = "not_allowed"

    fdb_code: str | Coding | None = Field(
        default=None, json_schema_extra={"commands_api_name": "prescribe"}
    )
    icd10_codes: conlist(str, max_length=2) = Field(  # type: ignore[valid-type]
        default=[], json_schema_extra={"commands_api_name": "indications"}
    )
    sig: str = ""
    days_supply: int | None = None
    quantity_to_dispense: Decimal | float | int | None = None
    type_to_dispense: ClinicalQuantity | None = None
    refills: int | None = None
    substitutions: Substitutions | None = None
    pharmacy: str | None = None
    prescriber_id: str | None = Field(
        default=None, json_schema_extra={"commands_api_name": "prescriber"}
    )
    supervising_provider_id: str | None = Field(
        default=None, json_schema_extra={"commands_api_name": "supervising_provider"}
    )
    note_to_pharmacist: str | None = None

    # Compound medication fields
    compound_medication_id: str | None = Field(
        default=None, json_schema_extra={"commands_api_name": "compound_medication_id"}
    )
    compound_medication_data: CompoundMedicationData | None = Field(
        default=None, json_schema_extra={"commands_api_name": "compound_medication_data"}
    )

    def _has_fdb_code(self) -> bool:
        """Check if fdb_code is provided and non-empty."""
        if isinstance(self.fdb_code, dict):
            return self.fdb_code["code"].strip() != ""
        return self.fdb_code is not None and self.fdb_code.strip() != ""

    def _get_medication_coding_errors(self) -> list[InitErrorDetails]:
        """Validate a medication given as a coding: an FDB code or a Fullscript product."""
        if not isinstance(self.fdb_code, dict):
            return []

        system = self.fdb_code["system"]
        if system not in (CodeSystems.FDB, CodeSystems.FULLSCRIPT):
            message = (
                f"The 'coding.system' field must be '{CodeSystems.FDB}' "
                f"or '{CodeSystems.FULLSCRIPT}'."
            )
            return [self._create_error_detail("value", message, self.fdb_code)]

        if not self.fdb_code["code"].strip():
            message = "A medication coding needs its 'code'."
            return [self._create_error_detail("value", message, self.fdb_code)]

        if system == CodeSystems.FULLSCRIPT and not self.fdb_code.get("display", "").strip():
            message = "A Fullscript product needs its 'display', the product name."
            return [self._create_error_detail("value", message, self.fdb_code)]

        return []

    def _get_error_details(self, method: str) -> list[InitErrorDetails]:
        """Add compound medication and prescription count validation to the base validation."""
        errors = super()._get_error_details(method)
        errors.extend(self._get_medication_coding_errors())

        # Validate that exactly one medication type is provided
        has_fdb_code = self._has_fdb_code()
        has_compound_medication_id = (
            self.compound_medication_id is not None and self.compound_medication_id.strip() != ""
        )
        has_compound_medication_data = self.compound_medication_data is not None

        medication_types_provided = sum(
            [has_fdb_code, has_compound_medication_id, has_compound_medication_data]
        )

        if medication_types_provided > 1:
            errors.append(
                self._create_error_detail(
                    "value",
                    "Cannot specify multiple medication types. Choose one of: 'fdb_code', 'compound_medication_id', or 'compound_medication_data'.",
                    None,
                )
            )

        # Validate compound medication ID if provided
        if (
            self.compound_medication_id
            and self.compound_medication_id.strip() != ""
            and
            # Check if compound medication exists
            not CompoundMedicationModel.objects.filter(id=self.compound_medication_id).exists()
        ):
            errors.append(
                self._create_error_detail(
                    "value",
                    f"Compound medication with ID {self.compound_medication_id} does not exist.",
                    self.compound_medication_id,
                )
            )

        # Validate compound medication data if provided
        if self.compound_medication_data is not None:
            compound_med_errors = CompoundMedicationEffect.validate_compound_medication_fields(
                formulation=self.compound_medication_data.formulation,
                potency_unit_code=self.compound_medication_data.potency_unit_code,
                controlled_substance=self.compound_medication_data.controlled_substance,
                controlled_substance_ndc=self.compound_medication_data.controlled_substance_ndc,
            )
            errors.extend(compound_med_errors)

        if len(self.sig) > _SIG_MAX_LENGTH:
            errors.append(
                self._create_error_detail(
                    "value", f"Sig cannot be longer than {_SIG_MAX_LENGTH} characters", self.sig
                )
            )

        if (
            self.note_to_pharmacist is not None
            and len(self.note_to_pharmacist) > _NOTE_TO_PHARMACIST_MAX_LENGTH
        ):
            errors.append(
                self._create_error_detail(
                    "value",
                    "Note to pharmacist cannot be longer than "
                    f"{_NOTE_TO_PHARMACIST_MAX_LENGTH} characters",
                    self.note_to_pharmacist,
                )
            )

        if self.refills is not None and not _REFILLS_MIN <= self.refills <= _REFILLS_MAX:
            errors.append(
                self._create_error_detail(
                    "value",
                    f"Refills must be between {_REFILLS_MIN} and {_REFILLS_MAX}",
                    self.refills,
                )
            )

        if self.quantity_to_dispense is not None and self.quantity_to_dispense <= 0:
            errors.append(
                self._create_error_detail(
                    "value",
                    "Quantity to dispense must be greater than 0",
                    self.quantity_to_dispense,
                )
            )

        return errors

    def _process_compound_medication_fields(self, data: dict[str, Any]) -> dict[str, Any]:
        """
        Process compound medication fields in prescription data.

        Args:
            data: Dictionary containing prescription data

        Returns:
            Processed dictionary with compound medication transformations applied
        """
        # Process nested compound medication values if present
        if "compound_medication_values" in data:
            compound_med_data = data["compound_medication_values"]
            processed_compound_data = CompoundMedicationEffect.process_compound_medication_data(
                compound_med_data
            )
            data["compound_medication_values"] = processed_compound_data

        return data

    @property
    def values(self) -> dict:
        """The Prescribe command's field values."""
        values = super().values

        if self.is_dirty("quantity_to_dispense"):
            values["quantity_to_dispense"] = (
                str(Decimal(self.quantity_to_dispense)) if self.quantity_to_dispense else None
            )

        if self.is_dirty("compound_medication_id") and self.compound_medication_id:
            values["compound_medication_values"] = {"id": values.pop("compound_medication_id")}

        # Handle compound medication data
        elif (
            "compound_medication_data" in values and values["compound_medication_data"] is not None
        ):
            # Convert CompoundMedicationData to the expected nested structure
            compound_data = values.pop("compound_medication_data")
            if isinstance(compound_data, CompoundMedicationData):
                values["compound_medication_values"] = compound_data.to_dict()

        return values

    def originate(self, line_number: int = -1, commit: bool = False) -> Effect:
        """Originate a new command in the note body with explicit compound medication processing."""
        self._validate_before_effect("originate")

        # Get raw values and apply explicit processing for compound medications
        raw_data = self.values
        processed_data = self._process_compound_medication_fields(raw_data)

        return Effect(
            type=f"ORIGINATE_{self.constantized_key()}_COMMAND",
            payload=json.dumps(
                {
                    "command": self.command_uuid,
                    "note": self.note_uuid,
                    "data": processed_data,
                    "line_number": line_number,
                }
            ),
        )

    def edit(self) -> Effect:
        """Edit the command with explicit compound medication processing."""
        self._validate_before_effect("edit")

        # Get raw values and apply explicit processing for compound medications
        raw_data = self.values
        processed_data = self._process_compound_medication_fields(raw_data)

        return Effect(
            type=f"EDIT_{self.constantized_key()}_COMMAND",
            payload=json.dumps(
                {
                    "command": self.command_uuid,
                    "data": processed_data,
                }
            ),
        )

    def send(self, practice_location_override: UUID | str | None = None) -> Effect:
        """Fire the send effect, optionally overriding the prescriber's practice location.

        When ``practice_location_override`` (a PracticeLocation id) is provided, the
        outgoing NewRx uses that location's address as the prescriber address.
        This lets a plugin ship white-bagged medications to a chosen office per prescription.
        """
        self._validate_before_effect("send")

        payload: dict[str, Any] = {"command": self.command_uuid}
        if practice_location_override is not None:
            if not PracticeLocation.objects.filter(id=practice_location_override).exists():
                raise ValueError(
                    f"Practice location with ID {practice_location_override} does not exist."
                )
            payload["practice_location_override"] = str(practice_location_override)

        return Effect(
            type=f"SEND_{self.constantized_key()}_COMMAND",
            payload=json.dumps(payload),
        )


__exports__ = (
    "PrescribeCommand",
    "CompoundMedicationData",
    # Not defined here but used in a current plugin
    "ClinicalQuantity",
    "Decimal",
)
