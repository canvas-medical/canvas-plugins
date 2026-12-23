from hmac import compare_digest
from http import HTTPStatus
from typing import Any

from canvas_sdk.effects import Effect
from canvas_sdk.effects.simple_api import JSONResponse, Response
from canvas_sdk.handlers.simple_api import APIKeyCredentials, SimpleAPI, api
from northside__custom_data_room_booking.models.proxy import StaffProxy
from northside__custom_data_room_booking.models.room import Room


class RoomBookingAPI(SimpleAPI):
    """API for listing staff and creating rooms."""

    PREFIX = ""

    def authenticate(self, credentials: APIKeyCredentials) -> bool:  # type: ignore[override]
        """Validate the request's API key against the stored secret."""
        return compare_digest(credentials.key.encode(), self.secrets["my-api-key"].encode())

    @api.get("/staff")
    def list_staff(self) -> list[Response | Effect]:
        """Return up to 50 staff members with id and display name."""
        staff = StaffProxy.objects.all()[:50]
        return [
            JSONResponse(
                {
                    "staff": [
                        {
                            "id": str(s.id),
                            "name": s.display_name,
                        }
                        for s in staff
                    ]
                }
            )
        ]

    @api.post("/rooms")
    def create_room(self) -> list[Response | Effect]:
        """Create a new room. Requires a JSON body with a 'name' field."""
        body: Any = self.request.json()
        name = body.get("name")
        if not name:
            return [JSONResponse({"error": "name is required"}, status_code=HTTPStatus.BAD_REQUEST)]
        room = Room.objects.create(name=name)
        return [
            JSONResponse({"dbid": room.dbid, "name": room.name}, status_code=HTTPStatus.CREATED)
        ]
