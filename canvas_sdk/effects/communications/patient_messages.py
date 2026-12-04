from typing import Any, Literal

from pydantic_core import InitErrorDetails

from canvas_sdk.effects.base import EffectType, _BaseEffect
from canvas_sdk.v1.data import Patient, PatientContactPoint
from canvas_sdk.v1.data.common import ContactPointState, ContactPointSystem

Channel = Literal["text", "email"]

# Carriers refuse longer texts.
MAX_TEXT_BODY_LENGTH = 1600

CHANNEL_SYSTEMS: dict[str, str] = {
    "text": ContactPointSystem.PHONE,
    "email": ContactPointSystem.EMAIL,
}


def has_eligible_contact_point(patient_id: str, channel: str) -> bool:
    """Whether the patient has a contact point Canvas may message on this channel.

    Eligible means consented, verified, active and not opted out, the rule Canvas uses for
    automated patient messages plus an explicit opt-out check.
    """
    return PatientContactPoint.objects.filter(
        patient__id=patient_id,
        system=CHANNEL_SYSTEMS[channel],
        has_consent=True,
        opted_out=False,
        last_verified__isnull=False,
        state=ContactPointState.ACTIVE,
    ).exists()


class _SendPatientMessageEffect(_BaseEffect):
    """Base for effects that message a patient through Canvas.

    A successful ``apply()`` means Canvas accepted the message for sending, not that it was
    delivered. Whether and where it is sent is decided at send time: the instance must have
    patient messaging enabled for the channel, and the patient's contact points are checked
    again then. Canvas sends to the top-ranked eligible contact point.

    Canvas retries temporary provider failures itself and reports no result back to the
    plugin; ``.set_async(max_retries=...)`` does not change retries for these effects. The
    same message to the same patient on the same channel is sent at most once an hour.
    """

    patient_id: str

    def _channels(self) -> list[str]:
        raise NotImplementedError

    def _content_errors(self) -> list[InitErrorDetails]:
        return []

    def _text_body_errors(self, body: str) -> list[InitErrorDetails]:
        if len(body) <= MAX_TEXT_BODY_LENGTH:
            return []
        return [
            self._create_error_detail(
                "value", f"Text body is longer than {MAX_TEXT_BODY_LENGTH} characters", body
            )
        ]

    def _get_error_details(self, method: Any) -> list[InitErrorDetails]:
        errors = super()._get_error_details(method)
        errors.extend(self._content_errors())
        if not self._channels():
            return errors

        patient = Patient.objects.filter(id=self.patient_id).values("active", "deceased").first()
        if patient is None:
            errors.append(
                self._create_error_detail("value", "Patient does not exist", self.patient_id)
            )
        elif not patient["active"] or patient["deceased"]:
            errors.append(
                self._create_error_detail(
                    "value", "Patient is inactive or deceased", self.patient_id
                )
            )
        elif not any(
            has_eligible_contact_point(self.patient_id, channel) for channel in self._channels()
        ):
            errors.append(
                self._create_error_detail(
                    "value",
                    "Patient has no eligible contact point for " + " or ".join(self._channels()),
                    self.patient_id,
                )
            )

        return errors


class SendPatientText(_SendPatientMessageEffect):
    """Text the patient's top-ranked eligible phone number.

    A number that cannot take texts is skipped for the next eligible one. The body is at most
    ``MAX_TEXT_BODY_LENGTH`` characters.
    """

    class Meta:
        effect_type = EffectType.SEND_PATIENT_TEXT

    body: str

    def _channels(self) -> list[str]:
        return ["text"]

    def _content_errors(self) -> list[InitErrorDetails]:
        if not self.body.strip():
            return [self._create_error_detail("value", "Text body is empty", self.body)]
        return self._text_body_errors(self.body)

    @property
    def values(self) -> dict[str, Any]:
        """The patient and the text."""
        return {"patient_id": self.patient_id, "body": self.body}


class SendPatientEmail(_SendPatientMessageEffect):
    """Email the patient's top-ranked eligible email address.

    The HTML is sanitized before sending: scripts, forms and positioning styles are removed.
    """

    class Meta:
        effect_type = EffectType.SEND_PATIENT_EMAIL

    subject: str
    html_content: str
    text_content: str | None = None

    def _channels(self) -> list[str]:
        return ["email"]

    def _content_errors(self) -> list[InitErrorDetails]:
        return [
            self._create_error_detail("value", f"Email {name} is empty", value)
            for name, value in (("subject", self.subject), ("html_content", self.html_content))
            if not value.strip()
        ]

    @property
    def values(self) -> dict[str, Any]:
        """The patient and the email."""
        return {
            "patient_id": self.patient_id,
            "subject": self.subject,
            "html_content": self.html_content,
            "text_content": self.text_content,
        }


class SendPatientNotification(_SendPatientMessageEffect):
    """Message the patient on every requested channel that has an eligible contact point.

    Valid when at least one requested channel qualifies; Canvas sends only on those. Each
    channel follows the rules of ``SendPatientText`` or ``SendPatientEmail``.
    """

    class Meta:
        effect_type = EffectType.SEND_PATIENT_NOTIFICATION

    body: str | None = None
    subject: str | None = None
    html_content: str | None = None
    text_content: str | None = None
    channels: list[Channel] = ["text", "email"]

    def _channels(self) -> list[str]:
        return list(self.channels)

    def _content_errors(self) -> list[InitErrorDetails]:
        if not self.channels:
            return [self._create_error_detail("value", "No channels requested", self.channels)]
        errors = [
            self._create_error_detail("value", f"Duplicate channel: {channel}", self.channels)
            for channel in sorted(set(self.channels))
            if self.channels.count(channel) > 1
        ]
        required = {"text": ("body",), "email": ("subject", "html_content")}
        errors.extend(
            self._create_error_detail("value", f"{name} is required for {channel}", None)
            for channel in dict.fromkeys(self.channels)
            for name in required[channel]
            if not (getattr(self, name) or "").strip()
        )
        if "text" in self.channels and self.body:
            errors.extend(self._text_body_errors(self.body))
        return errors

    @property
    def values(self) -> dict[str, Any]:
        """The patient, the requested channels and the content for each."""
        return {
            "patient_id": self.patient_id,
            "channels": list(self.channels),
            "body": self.body,
            "subject": self.subject,
            "html_content": self.html_content,
            "text_content": self.text_content,
        }


__exports__ = ("SendPatientEmail", "SendPatientNotification", "SendPatientText")
