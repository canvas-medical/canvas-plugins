import datetime
import json
from typing import Any
from uuid import UUID

from pydantic_core import InitErrorDetails

from canvas_generated.messages.effects_pb2 import EffectType
from canvas_sdk.effects import Effect
from canvas_sdk.effects.note.base import NoteOrAppointmentABC
from canvas_sdk.effects.note_metadata.base import _NoteMetadata
from canvas_sdk.effects.patient.base import Patient as PatientEffect
from canvas_sdk.v1.data import Appointment as AppointmentModel
from canvas_sdk.v1.data import Claim, NoteType, Staff
from canvas_sdk.v1.data import Note as NoteModel
from canvas_sdk.v1.data import Patient as PatientModel
from canvas_sdk.v1.data.claim import ClaimQueues
from canvas_sdk.v1.data.note import NoteStates, NoteTypeCategories

# The states in which Note.update() can change a note's type.
NOTE_TYPE_CHANGEABLE_STATES = (
    NoteStates.NEW,
    NoteStates.CONVERTED,
    NoteStates.UNLOCKED,
    NoteStates.UNDELETED,
    NoteStates.PUSHED,
)

# The claim queues of a claim that has been submitted.
SUBMITTED_CLAIM_QUEUES = (
    ClaimQueues.FILED_AWAITING_RESPONSE,
    ClaimQueues.REJECTED_NEEDS_REVIEW,
    ClaimQueues.ADJUDICATED_OPEN_BALANCE,
    ClaimQueues.PATIENT_BALANCE,
    ClaimQueues.ZERO_BALANCE,
)

TRANSITION_STATE_MATRIX = {
    NoteStates.NEW: [
        NoteStates.LOCKED,
        NoteStates.SIGNED,
        NoteStates.PUSHED,
        NoteStates.DISCHARGED,
        NoteStates.DELETED,
    ],
    NoteStates.CONVERTED: [
        NoteStates.LOCKED,
        NoteStates.SIGNED,
        NoteStates.PUSHED,
        NoteStates.DISCHARGED,
        NoteStates.DELETED,
    ],
    NoteStates.LOCKED: [NoteStates.SIGNED, NoteStates.UNLOCKED],
    NoteStates.UNLOCKED: [
        NoteStates.LOCKED,
        NoteStates.SIGNED,
        NoteStates.PUSHED,
        NoteStates.DISCHARGED,
        NoteStates.DELETED,
    ],
    NoteStates.SIGNED: [NoteStates.UNLOCKED, NoteStates.SIGNED],
    NoteStates.PUSHED: [
        NoteStates.LOCKED,
        NoteStates.SIGNED,
        NoteStates.PUSHED,
        NoteStates.DELETED,
    ],
    NoteStates.DELETED: [NoteStates.UNDELETED],
    NoteStates.UNDELETED: [
        NoteStates.LOCKED,
        NoteStates.SIGNED,
        NoteStates.PUSHED,
        NoteStates.DISCHARGED,
        NoteStates.DELETED,
    ],
}

APPOINTMENT_TRANSITION_MATRIX = {
    NoteStates.SCHEDULING: [NoteStates.BOOKED, NoteStates.DELETED],
    NoteStates.BOOKED: [
        NoteStates.CONVERTED,
        NoteStates.SCHEDULING,
        NoteStates.CANCELLED,
        NoteStates.NOSHOW,
    ],
    NoteStates.REVERTED: [
        NoteStates.CONVERTED,
        NoteStates.SCHEDULING,
        NoteStates.CANCELLED,
        NoteStates.NOSHOW,
    ],
    NoteStates.CANCELLED: [NoteStates.REVERTED],
    NoteStates.NOSHOW: [NoteStates.LOCKED, NoteStates.CONVERTED],
    NoteStates.LOCKED: [NoteStates.UNLOCKED],
}


def transition_matrix_for(category: str | None) -> dict[NoteStates, list[NoteStates]]:
    """Return the state-transition matrix for a note type ``category``."""
    if category == NoteTypeCategories.APPOINTMENT:
        return APPOINTMENT_TRANSITION_MATRIX
    return TRANSITION_STATE_MATRIX


ACTION_STATE_MATRIX = {
    "lock": NoteStates.LOCKED,
    "unlock": NoteStates.UNLOCKED,
    "sign": NoteStates.SIGNED,
    "push_charges": NoteStates.PUSHED,
    "check_in": NoteStates.CONVERTED,
    "no_show": NoteStates.NOSHOW,
    "delete": NoteStates.DELETED,
    "undelete": NoteStates.UNDELETED,
    "discharge": NoteStates.DISCHARGED,
}


class Note(NoteOrAppointmentABC):
    """
    Effect to create a visit note.

    Attributes:
        note_type_id (UUID | str): The ID of the note type.
        datetime_of_service (datetime.datetime): The date and time of the service.
        patient_id (str | Patient): The ID of the patient or a Patient effect object.
    """

    class Meta:
        effect_type = "NOTE"

    note_type_id: UUID | str | None = None
    datetime_of_service: datetime.datetime | None = None
    patient_id: str | PatientEffect | None = None
    title: str | None = None
    related_data: dict | None = None
    supervising_provider_id: str | None = None

    def push_charges(self) -> Effect:
        """Pushes BillingLineItems from the Note to the associated Claim. Identicial to clicking the Push Charges button in the note footer."""
        self._validate_before_effect("push_charges")
        return Effect(
            type=EffectType.PUSH_NOTE_CHARGES,
            payload=json.dumps({"data": {"note": str(self.instance_id)}}),
        )

    def unlock(self) -> Effect:
        """Unlocks the note to allow further edits."""
        self._validate_before_effect("unlock")
        return Effect(
            type=EffectType.UNLOCK_NOTE,
            payload=json.dumps({"data": {"note": str(self.instance_id)}}),
        )

    def lock(self) -> Effect:
        """Locks the note to prevent further edits."""
        self._validate_before_effect("lock")
        return Effect(
            type=EffectType.LOCK_NOTE,
            payload=json.dumps({"data": {"note": str(self.instance_id)}}),
        )

    def sign(self) -> Effect:
        """Signs the note."""
        self._validate_before_effect("sign")
        return Effect(
            type=EffectType.SIGN_NOTE,
            payload=json.dumps({"data": {"note": str(self.instance_id)}}),
        )

    def check_in(self) -> Effect:
        """Mark the note as checked-in."""
        self._validate_before_effect("check_in")
        return Effect(
            type=EffectType.CHECK_IN_NOTE,
            payload=json.dumps({"data": {"note": str(self.instance_id)}}),
        )

    def no_show(self) -> Effect:
        """Mark the note as no-show."""
        self._validate_before_effect("no_show")
        return Effect(
            type=EffectType.NO_SHOW_NOTE,
            payload=json.dumps({"data": {"note": str(self.instance_id)}}),
        )

    def delete(self) -> Effect:
        """Deletes the note."""
        self._validate_before_effect("delete")
        return Effect(
            type=EffectType.DELETE_NOTE,
            payload=json.dumps({"data": {"note": str(self.instance_id)}}),
        )

    def undelete(self) -> Effect:
        """Restores a previously deleted note."""
        self._validate_before_effect("undelete")
        return Effect(
            type=EffectType.UNDELETE_NOTE,
            payload=json.dumps({"data": {"note": str(self.instance_id)}}),
        )

    def discharge(self) -> Effect:
        """Locks and discharges an inpatient note."""
        self._validate_before_effect("discharge")
        return Effect(
            type=EffectType.DISCHARGE_NOTE,
            payload=json.dumps({"data": {"note": str(self.instance_id)}}),
        )

    def upsert_metadata(self, key: str, value: str) -> Effect:
        """
        Upserts a metadata record to the note.

        Args:
            key (str): The key of the metadata.
            value (str): The value of the metadata.

        Returns:
            Effect: An effect that upserts the metadata record to the note.

        Raises:
            ValueError: If instance_id is not set.
        """
        if not self.instance_id:
            raise ValueError("Field 'instance_id' is required to upsert metadata.")
        return _NoteMetadata(note_id=self.instance_id, key=key).upsert(value=value)

    def _validate_state_transition(
        self, note: NoteModel, next_state: NoteStates
    ) -> tuple[bool, InitErrorDetails | None]:
        """Validates state transitions for the note."""
        current_state = note.current_state.state if note.current_state else None

        if not current_state:
            return False, self._create_error_detail(
                "value", "Unsupported state transitions", next_state
            )

        is_sig_required = note.note_type_version.is_sig_required
        if next_state == NoteStates.SIGNED and not is_sig_required:
            return False, self._create_error_detail(
                "value", "Cannot sign a note that does not require a signature.", next_state
            )

        if (
            next_state == NoteStates.CONVERTED or next_state == NoteStates.NOSHOW
        ) and note.note_type_version.category != NoteTypeCategories.APPOINTMENT:
            return False, self._create_error_detail(
                "value",
                "Only appointments can be checked in or marked as no-show.",
                next_state,
            )

        if (
            next_state == NoteStates.DISCHARGED
            and note.note_type_version.category != NoteTypeCategories.INPATIENT
        ):
            return False, self._create_error_detail(
                "value",
                "Only inpatient notes can be discharged.",
                next_state,
            )

        return True, None

    def _note_type_change_errors(
        self, note_id: UUID | str, note_type_id: UUID | str
    ) -> list[InitErrorDetails]:
        """Return the reasons the note's type cannot change to ``note_type_id``, if any.

        A missing note or note type has its own "does not exist" error, so nothing is
        returned for either here.
        """
        note = (
            NoteModel.objects.filter(id=note_id)
            .values_list(
                "dbid",
                "current_state__state",
                "note_type_version__category",
                "note_type_version__unique_identifier",
                "note_type_version__is_billable",
            )
            .first()
        )
        # Every version of a note type shares its id; only the current one is undeprecated.
        new_type = (
            NoteType.objects.filter(id=note_type_id, deprecated_at__isnull=True)
            .values_list(
                "name",
                "category",
                "unique_identifier",
                "is_active",
                "is_scheduleable",
                "is_billable",
            )
            .first()
        )
        if not note or not new_type:
            return []

        note_dbid, state, category, unique_identifier, is_billable = note
        name, new_category, new_unique_identifier, is_active, is_scheduleable, new_is_billable = (
            new_type
        )
        errors = []

        if state not in NOTE_TYPE_CHANGEABLE_STATES:
            errors.append(
                self._create_error_detail(
                    "value",
                    "Only a new, checked-in, unlocked, restored or pushed note's type can be "
                    "changed.",
                    note_type_id,
                )
            )
        if category != NoteTypeCategories.ENCOUNTER or new_category != NoteTypeCategories.ENCOUNTER:
            errors.append(
                self._create_error_detail(
                    "value", "Only encounter notes can change type.", note_type_id
                )
            )
        if not is_active:
            errors.append(
                self._create_error_detail(
                    "value", f"The {name} note type is inactive.", note_type_id
                )
            )
        if not is_scheduleable and AppointmentModel.objects.filter(note_id=note_dbid).exists():
            errors.append(
                self._create_error_detail(
                    "value",
                    f"The {name} note type isn't scheduleable, and this note has an appointment, "
                    "which would take the same type.",
                    note_type_id,
                )
            )
        if new_unique_identifier == unique_identifier:
            errors.append(
                self._create_error_detail(
                    "value", "The note already has that note type.", note_type_id
                )
            )
        if (
            is_billable
            and Claim.objects.filter(
                note_id=note_dbid, current_queue__queue_sort_ordering__in=SUBMITTED_CLAIM_QUEUES
            ).exists()
        ):
            errors.append(
                self._create_error_detail(
                    "value",
                    "This note's claim has already been submitted, so its type can't be changed."
                    if new_is_billable
                    else "This note's claim has already been submitted. Move the claim to Trash "
                    "before changing to a non-billable note type.",
                    note_type_id,
                )
            )
        return errors

    def _get_error_details(self, method: Any) -> list[InitErrorDetails]:
        """
        Validates the note type category and returns a list of error details if validation fails.

        Args:
            method (Any): The method being validated.

        Returns:
            list[InitErrorDetails]: A list of error details for invalid note type categories.
        """
        errors = super()._get_error_details(method)

        if method in ACTION_STATE_MATRIX:
            if not self.instance_id:
                errors.append(
                    self._create_error_detail(
                        "missing",
                        "Field 'instance_id' is required.",
                        None,
                    )
                )
                return errors
            elif not (note := NoteModel.objects.filter(id=self.instance_id).first()):
                errors.append(
                    self._create_error_detail(
                        "value",
                        f"Note with ID {self.instance_id} does not exist.",
                        self.instance_id,
                    )
                )
                return errors

            if note.note_type_version.category in (
                NoteTypeCategories.LETTER,
                NoteTypeCategories.MESSAGE,
            ):
                errors.append(
                    self._create_error_detail(
                        "value",
                        f"Note with note type {note.note_type_version.name} cannot perform action '{method}'.",
                        note.note_type_version,
                    )
                )
                return errors

            if method == "push_charges" and (
                not note.note_type_version or not note.note_type_version.is_billable
            ):
                errors.append(
                    self._create_error_detail(
                        "value",
                        f"Note with note type {note.note_type_version} is not billable and has no associated claim.",
                        note.note_type_version,
                    )
                )
                return errors

            if method in ACTION_STATE_MATRIX:
                _, error = self._validate_state_transition(note, ACTION_STATE_MATRIX[method])

                if error:
                    errors.append(error)

            return errors

        if method == "create":
            if not self.note_type_id:
                errors.append(
                    self._create_error_detail(
                        "missing",
                        "Field 'note_type_id' is required to create a note.",
                        None,
                    )
                )

            if not self.datetime_of_service:
                errors.append(
                    self._create_error_detail(
                        "missing",
                        "Field 'datetime_of_service' is required to create a note.",
                        None,
                    )
                )

            if not self.patient_id:
                errors.append(
                    self._create_error_detail(
                        "missing",
                        "Field 'patient_id' is required to create a note.",
                        None,
                    )
                )

            if self.instance_id and NoteModel.objects.filter(id=self.instance_id).exists():
                errors.append(
                    self._create_error_detail(
                        "value",
                        f"Note with ID {self.instance_id} already exists.",
                        self.instance_id,
                    )
                )

        elif method == "update":
            if self.note_type_id and self.instance_id:
                errors.extend(self._note_type_change_errors(self.instance_id, self.note_type_id))
            if self.patient_id:
                errors.append(
                    self._create_error_detail(
                        "invalid",
                        "Field 'patient_id' cannot be updated for a note.",
                        self.patient_id,
                    )
                )

            if self.instance_id and not NoteModel.objects.filter(id=self.instance_id).exists():
                errors.append(
                    self._create_error_detail(
                        "value",
                        f"Note with ID {self.instance_id} does not exist.",
                        self.instance_id,
                    )
                )

        if self.note_type_id:
            note_type_category = (
                NoteType.objects.values_list("category", flat=True)
                .filter(id=self.note_type_id, deprecated_at__isnull=True)
                .first()
            )

            if not note_type_category:
                errors.append(
                    self._create_error_detail(
                        "value",
                        f"Note type with ID {self.note_type_id} does not exist.",
                        self.note_type_id,
                    )
                )
            elif note_type_category in (
                NoteTypeCategories.APPOINTMENT,
                NoteTypeCategories.SCHEDULE_EVENT,
                NoteTypeCategories.MESSAGE,
                NoteTypeCategories.LETTER,
            ):
                errors.append(
                    self._create_error_detail(
                        "value",
                        f"Visit note type cannot be of type: {note_type_category}.",
                        self.note_type_id,
                    )
                )

        if (
            self.patient_id
            and isinstance(self.patient_id, str)
            and not PatientModel.objects.filter(id=self.patient_id).exists()
        ):
            errors.append(
                self._create_error_detail(
                    "value",
                    f"Patient with ID {self.patient_id} does not exist.",
                    self.patient_id,
                )
            )

        if (
            self.supervising_provider_id
            and not Staff.objects.filter(id=self.supervising_provider_id).exists()
        ):
            errors.append(
                self._create_error_detail(
                    "value",
                    f"Supervising provider with ID {self.supervising_provider_id} does not exist.",
                    self.supervising_provider_id,
                )
            )

        return errors


__exports__ = ("Note",)
