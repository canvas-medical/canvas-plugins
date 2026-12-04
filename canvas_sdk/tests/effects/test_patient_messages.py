import datetime
import json

import pytest
from pydantic import ValidationError

from canvas_sdk.effects.base import EffectType
from canvas_sdk.effects.communications import (
    SendPatientEmail,
    SendPatientNotification,
    SendPatientText,
)
from canvas_sdk.test_utils.factories import PatientContactPointFactory, PatientFactory
from canvas_sdk.v1.data import Patient
from canvas_sdk.v1.data.common import ContactPointState, ContactPointSystem


def _patient(**kwargs: object) -> Patient:
    patient: Patient = PatientFactory.create(**kwargs)
    return patient


def _email(patient: Patient, **kwargs: object) -> None:
    PatientContactPointFactory.create(
        patient=patient, system=ContactPointSystem.EMAIL, value="a@example.com", **kwargs
    )


def _errors(effect: SendPatientText | SendPatientEmail | SendPatientNotification) -> str:
    with pytest.raises(ValidationError) as exc:
        effect.apply()
    return str(exc.value)


@pytest.mark.django_db
def test_text_to_eligible_phone_applies() -> None:
    """A consented, verified, active, not opted out phone makes the text valid."""
    patient = _patient()
    PatientContactPointFactory.create(patient=patient)

    effect = SendPatientText(patient_id=patient.id, body="hi").apply()

    assert effect.type == EffectType.SEND_PATIENT_TEXT
    assert json.loads(effect.payload) == {"data": {"patient_id": patient.id, "body": "hi"}}


@pytest.mark.django_db
def test_unknown_patient_fails() -> None:
    """A patient id that matches no patient fails validation."""
    assert "Patient does not exist" in _errors(SendPatientText(patient_id="nope", body="hi"))


@pytest.mark.django_db
@pytest.mark.parametrize("fields", [{"active": False}, {"deceased": True}])
def test_inactive_or_deceased_patient_fails(fields: dict) -> None:
    """Inactive and deceased patients fail validation even with an eligible phone."""
    patient = _patient(**fields)
    PatientContactPointFactory.create(patient=patient)

    assert "inactive or deceased" in _errors(SendPatientText(patient_id=patient.id, body="hi"))


@pytest.mark.django_db
@pytest.mark.parametrize(
    "fields",
    [
        {"has_consent": False},
        # Consent given again without clearing an opt-out.
        {"opted_out": True},
        # The state a STOP reply or a Twilio 21610 leaves behind.
        {"opted_out": True, "has_consent": False},
        {"last_verified": None},
        {"state": ContactPointState.DELETED},
    ],
)
def test_ineligible_phone_fails(fields: dict) -> None:
    """Unconsented, opted out, unverified or deleted phones are not eligible."""
    patient = _patient()
    PatientContactPointFactory.create(patient=patient, **fields)

    assert "no eligible contact point for text" in _errors(
        SendPatientText(patient_id=patient.id, body="hi")
    )


@pytest.mark.django_db
def test_no_contact_points_fails() -> None:
    """A patient with nothing on file fails validation."""
    patient = _patient()

    assert "no eligible contact point" in _errors(SendPatientText(patient_id=patient.id, body="hi"))


@pytest.mark.django_db
def test_old_verification_is_eligible() -> None:
    """There is no age limit on last_verified."""
    patient = _patient()
    _email(patient, last_verified=datetime.datetime(2020, 1, 1, tzinfo=datetime.UTC))

    SendPatientEmail(patient_id=patient.id, subject="s", html_content="<p>h</p>").apply()


@pytest.mark.django_db
def test_text_does_not_use_an_email() -> None:
    """Eligibility is per channel."""
    patient = _patient()
    _email(patient)

    assert "no eligible contact point for text" in _errors(
        SendPatientText(patient_id=patient.id, body="hi")
    )


@pytest.mark.django_db
def test_empty_content_fails() -> None:
    """An empty text body, subject or html body fails validation."""
    patient = _patient()
    PatientContactPointFactory.create(patient=patient)
    _email(patient)

    assert "Text body is empty" in _errors(SendPatientText(patient_id=patient.id, body=" "))
    errors = _errors(SendPatientEmail(patient_id=patient.id, subject="", html_content=""))
    assert "Email subject is empty" in errors
    assert "Email html_content is empty" in errors


@pytest.mark.django_db
def test_email_payload() -> None:
    """The email payload carries the patient and the content."""
    patient = _patient()
    _email(patient)

    effect = SendPatientEmail(
        patient_id=patient.id, subject="s", html_content="<p>h</p>", text_content="h"
    ).apply()

    assert effect.type == EffectType.SEND_PATIENT_EMAIL
    assert json.loads(effect.payload)["data"] == {
        "patient_id": patient.id,
        "subject": "s",
        "html_content": "<p>h</p>",
        "text_content": "h",
    }


@pytest.mark.django_db
def test_notification_valid_when_one_channel_qualifies() -> None:
    """A notification is valid when any requested channel has an eligible contact point."""
    patient = _patient()
    _email(patient)

    effect = SendPatientNotification(
        patient_id=patient.id, body="hi", subject="s", html_content="<p>h</p>"
    ).apply()

    assert effect.type == EffectType.SEND_PATIENT_NOTIFICATION
    assert json.loads(effect.payload)["data"]["channels"] == ["text", "email"]


@pytest.mark.django_db
def test_notification_fails_when_no_channel_qualifies() -> None:
    """A notification fails when none of the requested channels qualifies."""
    patient = _patient()
    _email(patient)

    assert "no eligible contact point for text" in _errors(
        SendPatientNotification(patient_id=patient.id, body="hi", channels=["text"])
    )


@pytest.mark.django_db
def test_notification_requires_content_only_for_requested_channels() -> None:
    """Email content is not required when only text is requested."""
    patient = _patient()
    PatientContactPointFactory.create(patient=patient)

    SendPatientNotification(patient_id=patient.id, body="hi", channels=["text"]).apply()
    errors = _errors(SendPatientNotification(patient_id=patient.id, channels=["text", "email"]))
    assert "body is required for text" in errors
    assert "subject is required for email" in errors
    assert "html_content is required for email" in errors


@pytest.mark.django_db
def test_notification_rejects_empty_or_unknown_channels() -> None:
    """Channels must be a non-empty subset of text and email."""
    patient = _patient()
    PatientContactPointFactory.create(patient=patient)

    assert "No channels requested" in _errors(
        SendPatientNotification(patient_id=patient.id, body="hi", channels=[])
    )
    with pytest.raises(ValidationError):
        SendPatientNotification(patient_id=patient.id, body="hi", channels=["fax"])  # type: ignore[list-item]


@pytest.mark.django_db
def test_notification_rejects_duplicate_channels() -> None:
    """A channel may appear only once in channels."""
    patient = _patient()
    PatientContactPointFactory.create(patient=patient)

    assert "Duplicate channel: text" in _errors(
        SendPatientNotification(patient_id=patient.id, body="hi", channels=["text", "text"])
    )


@pytest.mark.django_db
def test_notification_empty_channels_reports_only_no_channels() -> None:
    """Empty channels reports that no channel was requested, not an eligibility error."""
    patient = _patient()

    errors = _errors(SendPatientNotification(patient_id=patient.id, body="hi", channels=[]))
    assert "No channels requested" in errors
    assert "no eligible contact point" not in errors


@pytest.mark.django_db
def test_text_body_length_limit() -> None:
    """A text body may be up to 1600 characters, for both the text and the notification."""
    patient = _patient()
    PatientContactPointFactory.create(patient=patient)

    SendPatientText(patient_id=patient.id, body="a" * 1600).apply()
    SendPatientNotification(patient_id=patient.id, body="a" * 1600, channels=["text"]).apply()
    assert "Text body is longer than 1600 characters" in _errors(
        SendPatientText(patient_id=patient.id, body="a" * 1601)
    )
    assert "Text body is longer than 1600 characters" in _errors(
        SendPatientNotification(patient_id=patient.id, body="a" * 1601, channels=["text"])
    )
