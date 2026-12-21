import datetime
import json
import uuid
from collections.abc import Callable

import pytest
from pydantic import ValidationError
from pytest_django.fixtures import DjangoAssertNumQueries

from canvas_sdk.effects import Effect, EffectType
from canvas_sdk.effects.patient_portal import PortalAccessGrant
from canvas_sdk.test_utils.factories import PortalAccessGrantFactory
from canvas_sdk.v1.data import PortalAccessGrant as PortalAccessGrantDataModel


def _messages(error: pytest.ExceptionInfo[ValidationError]) -> list[str]:
    return [e["msg"] for e in error.value.errors()]


@pytest.mark.django_db
def test_revoke_emits_the_revoke_effect_with_the_grant_and_reason() -> None:
    """The payload names the grant by its SDK id and carries the reason as given."""
    grant = PortalAccessGrantFactory.create()

    effect = PortalAccessGrant(grant_id=str(grant.id), reason="Custody changed").revoke()

    assert effect.type == EffectType.PATIENT_PORTAL__REVOKE_ACCESS_GRANT
    assert json.loads(effect.payload) == {
        "data": {"grant_id": str(grant.id), "reason": "Custody changed"}
    }


@pytest.mark.django_db
def test_revoke_accepts_the_grant_id_as_a_uuid() -> None:
    """PortalAccessGrant.id is a UUID, so a plugin can pass it straight through."""
    grant = PortalAccessGrantFactory.create()

    effect = PortalAccessGrant(grant_id=grant.id, reason="Moved").revoke()

    assert json.loads(effect.payload)["data"]["grant_id"] == str(grant.id)


def test_grant_id_is_required() -> None:
    """A missing grant_id is refused with pydantic's Field required when the effect is built."""
    with pytest.raises(ValidationError) as error:
        PortalAccessGrant(reason="Moved")  # type: ignore[call-arg]

    assert [(e["loc"], e["msg"]) for e in error.value.errors()] == [
        (("grant_id",), "Field required")
    ]


def test_reason_is_required() -> None:
    """A missing reason is refused with pydantic's Field required when the effect is built."""
    with pytest.raises(ValidationError) as error:
        PortalAccessGrant(grant_id=str(uuid.uuid4()))  # type: ignore[call-arg]

    assert [(e["loc"], e["msg"]) for e in error.value.errors()] == [(("reason",), "Field required")]


@pytest.mark.parametrize("grant_id", ["", "not-a-uuid", "1234"])
@pytest.mark.django_db
def test_a_malformed_grant_id_is_refused(grant_id: str) -> None:
    """An id that isn't a UUID is refused before any lookup, so it can't reach a UUID column."""
    with pytest.raises(ValidationError) as error:
        PortalAccessGrant(grant_id=grant_id, reason="Moved").revoke()

    assert _messages(error) == [f"Portal access grant id '{grant_id}' is not a valid id."]


@pytest.mark.django_db
def test_a_grant_that_does_not_exist_is_refused() -> None:
    """A well-formed id that matches no grant is refused."""
    grant_id = str(uuid.uuid4())

    with pytest.raises(ValidationError) as error:
        PortalAccessGrant(grant_id=grant_id, reason="Moved").revoke()

    assert _messages(error) == [f"Portal access grant with id '{grant_id}' does not exist."]


@pytest.mark.django_db
def test_a_grant_already_ended_is_refused() -> None:
    """A grant with revoked_at set is refused with the message staff see in Canvas."""
    grant = PortalAccessGrantFactory.create(revoked_at=datetime.datetime.now(datetime.UTC))

    with pytest.raises(ValidationError) as error:
        PortalAccessGrant(grant_id=str(grant.id), reason="Moved").revoke()

    assert _messages(error) == ["This portal access was already removed."]


@pytest.mark.django_db
def test_a_flagged_grant_can_still_be_ended() -> None:
    """Only revoked_at blocks the effect: a grant the login flagged can still be removed."""
    grant = PortalAccessGrantFactory.create(flagged_at=datetime.datetime.now(datetime.UTC))

    effect = PortalAccessGrant(grant_id=str(grant.id), reason="Moved").revoke()

    assert effect.type == EffectType.PATIENT_PORTAL__REVOKE_ACCESS_GRANT


@pytest.mark.django_db
def test_a_grant_on_an_inactive_patient_can_still_be_ended() -> None:
    """The patient's active flag does not block the effect."""
    grant = PortalAccessGrantFactory.create(patient__active=False)

    effect = PortalAccessGrant(grant_id=str(grant.id), reason="Moved").revoke()

    assert effect.type == EffectType.PATIENT_PORTAL__REVOKE_ACCESS_GRANT


@pytest.mark.parametrize("reason", ["", "   ", "\n\t"])
@pytest.mark.django_db
def test_a_blank_reason_is_refused(reason: str) -> None:
    """An empty or whitespace-only reason is refused with the message staff see in Canvas."""
    grant = PortalAccessGrantFactory.create()

    with pytest.raises(ValidationError) as error:
        PortalAccessGrant(grant_id=str(grant.id), reason=reason).revoke()

    assert _messages(error) == ["Give a reason for removing portal access."]


@pytest.mark.django_db
def test_every_problem_is_reported_together() -> None:
    """A blank reason is reported alongside a grant problem, so one revoke() shows them all."""
    grant_id = str(uuid.uuid4())

    with pytest.raises(ValidationError) as error:
        PortalAccessGrant(grant_id=grant_id, reason=" ").revoke()

    assert _messages(error) == [
        f"Portal access grant with id '{grant_id}' does not exist.",
        "Give a reason for removing portal access.",
    ]


@pytest.mark.django_db
def test_a_loop_over_many_grants_skips_the_one_that_fails() -> None:
    """A CronTask ending many grants catches each refusal and still ends the rest."""
    first = PortalAccessGrantFactory.create()
    ended = PortalAccessGrantFactory.create(revoked_at=datetime.datetime.now(datetime.UTC))
    last = PortalAccessGrantFactory.create()

    effects: list[Effect] = []
    refused: list[str] = []
    for grant in PortalAccessGrantDataModel.objects.order_by("dbid"):
        try:
            effects.append(PortalAccessGrant(grant_id=grant.id, reason="Turned 18").revoke())
        except ValidationError:
            refused.append(str(grant.id))

    assert [json.loads(e.payload)["data"]["grant_id"] for e in effects] == [
        str(first.id),
        str(last.id),
    ]
    assert refused == [str(ended.id)]


@pytest.mark.django_db
def test_a_malformed_grant_id_makes_no_query(
    django_assert_num_queries: DjangoAssertNumQueries,
) -> None:
    """A malformed id is refused before the grant lookup runs."""
    with django_assert_num_queries(0), pytest.raises(ValidationError):
        PortalAccessGrant(grant_id="not-a-uuid", reason="Moved").revoke()


@pytest.mark.parametrize(
    "form",
    [lambda grant_id: grant_id.hex, lambda grant_id: str(grant_id).upper()],
    ids=["undashed", "uppercase"],
)
@pytest.mark.django_db
def test_other_uuid_forms_are_sent_in_dashed_lowercase(form: Callable[[uuid.UUID], str]) -> None:
    """Undashed and uppercase ids are accepted and sent in canonical form."""
    grant = PortalAccessGrantFactory.create()
    grant_id = uuid.UUID(str(grant.id))

    effect = PortalAccessGrant(grant_id=form(grant_id), reason="Moved").revoke()

    assert json.loads(effect.payload)["data"]["grant_id"] == str(grant_id)


def test_apply_is_not_supported() -> None:
    """apply() raises, so a plugin can't emit the effect without revoke()'s checks."""
    with pytest.raises(NotImplementedError, match=r"revoke\(\)"):
        PortalAccessGrant(grant_id=str(uuid.uuid4()), reason="Moved").apply()
