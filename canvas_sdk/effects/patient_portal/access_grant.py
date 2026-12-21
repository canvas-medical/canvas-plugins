import json
from typing import Any
from uuid import UUID

from pydantic_core import InitErrorDetails

from canvas_sdk.effects import Effect, EffectType
from canvas_sdk.effects.base import _BaseEffect
from canvas_sdk.v1.data import PortalAccessGrant as PortalAccessGrantDataModel


class PortalAccessGrant(_BaseEffect):
    """
    Effect to act on a portal login's access grant to a patient's chart that isn't its own.

    Attributes:
        grant_id (str | UUID): The grant's ``PortalAccessGrant.id`` from ``canvas_sdk.v1.data``.
        reason (str): Why access is being removed, recorded on the grant as staff record one
            when they remove access from the patient's Profile.
    """

    grant_id: str | UUID
    reason: str

    @property
    def values(self) -> dict[str, Any]:
        """The grant's id, in dashed lowercase form, and the reason."""
        return {"grant_id": str(UUID(str(self.grant_id))), "reason": self.reason}

    def _grant_errors(self) -> list[InitErrorDetails]:
        try:
            grant_id = UUID(str(self.grant_id))
        except ValueError:
            return [
                self._create_error_detail(
                    "value",
                    f"Portal access grant id '{self.grant_id}' is not a valid id.",
                    self.grant_id,
                )
            ]

        grant = PortalAccessGrantDataModel.objects.filter(id=grant_id).values("revoked_at").first()
        if grant is None:
            return [
                self._create_error_detail(
                    "value",
                    f"Portal access grant with id '{self.grant_id}' does not exist.",
                    self.grant_id,
                )
            ]
        if grant["revoked_at"] is not None:
            return [
                self._create_error_detail(
                    "value",
                    "This portal access was already removed.",
                    self.grant_id,
                )
            ]
        return []

    def _get_error_details(self, method: Any) -> list[InitErrorDetails]:
        errors = super()._get_error_details(method)

        if method == "revoke":
            errors.extend(self._grant_errors())
            if not self.reason.strip():
                errors.append(
                    self._create_error_detail(
                        "value",
                        "Give a reason for removing portal access.",
                        self.reason,
                    )
                )

        return errors

    def apply(self) -> Effect:
        """Not supported: ``revoke()`` checks the grant and returns the effect."""
        raise NotImplementedError("Use PortalAccessGrant.revoke() to end a portal access grant.")

    def revoke(self) -> Effect:
        """End one active grant, keeping it as history.

        Raises ``pydantic.ValidationError`` before the effect is returned when the grant id is
        malformed or matches no grant, the grant's access was already removed, or the reason is
        blank. A handler ending many grants can catch the error for each one and carry on.

        The grant ends when Canvas applies the effect, after the handler returns: the
        representative loses the chart, and a portal session they have open closes on its next
        live update. Nothing is returned to the plugin. The removal is attributed to the user
        whose action triggered the plugin, or to Canvas Bot when there is none, and is recorded
        in the grant's history as a staff removal is.
        """
        self._validate_before_effect("revoke")
        return Effect(
            type=EffectType.PATIENT_PORTAL__REVOKE_ACCESS_GRANT,
            payload=json.dumps({"data": self.values}),
        )


__exports__ = ("PortalAccessGrant",)
