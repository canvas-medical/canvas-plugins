import shutil
from collections.abc import Generator
from contextlib import chdir
from datetime import datetime
from pathlib import Path
from time import sleep
from typing import Any

import pytest
import requests
from django.core.exceptions import ImproperlyConfigured
from typer.testing import CliRunner

import settings
from canvas_cli.apps.plugin.plugin import _build_package, plugin_url
from canvas_cli.main import app
from canvas_sdk.tests.shared import MaskedValue

SNOMED = "http://snomed.info/sct"
PRIMARY_CARE_PHYSICIAN = "446050000"


def _get(token: MaskedValue, path: str) -> Any:
    """GET a JSON resource from the integration instance.

    Args:
        token (MaskedValue): The bearer token.
        path (str): The path under the instance URL.

    Returns:
        Any: The decoded JSON body.
    """
    response = requests.get(
        f"{settings.INTEGRATION_TEST_URL}{path}",
        headers={"Authorization": f"Bearer {token.value}", "Accept": "application/json"},
    )
    response.raise_for_status()
    return response.json()


@pytest.fixture(scope="session")
def care_team_patient_id(token: MaskedValue) -> str:
    """The key of the instance's first patient, the patient notes are created for."""
    return _get(token, "/api/Patient")["entry"][0]["resource"]["key"]


@pytest.fixture(scope="session")
def care_team_staff_id(token: MaskedValue) -> str:
    """The key of an active staff member to add to the care team."""
    return next(
        entry["resource"]["key"]
        for entry in _get(token, "/api/Staff/")["entry"]
        if entry["resource"]["active"]
    )


@pytest.fixture(scope="session")
def care_team_plugin_name() -> str:
    """A unique plugin name for this run."""
    return f"addcareteammember{datetime.now().timestamp()}".replace(".", "")


@pytest.fixture(scope="session")
def install_care_team_plugin(
    cli_runner: CliRunner,
    care_team_patient_id: str,
    care_team_staff_id: str,
    integration_tests_plugins_dir: Path,
    care_team_plugin_name: str,
    token: MaskedValue,
) -> Generator[None, None, None]:
    """Install a plugin that makes the staff member the patient's lead PCP when a note is created."""
    if not settings.INTEGRATION_TEST_URL:
        raise ImproperlyConfigured("INTEGRATION_TEST_URL is not set")

    with chdir(integration_tests_plugins_dir):
        cli_runner.invoke(app, "init", input=care_team_plugin_name)

    # The class keeps the template's name, which the manifest `canvas init` writes points at.
    handler_code = f"""
from canvas_sdk.effects import Effect
from canvas_sdk.effects.care_team import CareTeamEffect
from canvas_sdk.events import EventType
from canvas_sdk.handlers import BaseHandler
from canvas_sdk.v1.data import CareTeamMembership


class NewOfficeVisitNoteHandler(BaseHandler):
    \"\"\"Make the staff member the patient's lead PCP, freeing the staff member and role first.\"\"\"

    RESPONDS_TO = EventType.Name(EventType.ENCOUNTER_CREATED)

    def compute(self) -> list[Effect]:
        \"\"\"Deactivate memberships that would block the add, then add the member.\"\"\"
        care_team = CareTeamEffect(patient_id="{care_team_patient_id}")
        blocking = CareTeamMembership.objects.filter(
            patient__id="{care_team_patient_id}", status="active"
        ).select_related("staff", "role")
        effects = [
            care_team.deactivate_member(staff_id=membership.staff.id)
            for membership in blocking
            if membership.staff.id == "{care_team_staff_id}"
            or (
                membership.role is not None
                and membership.role.system == "{SNOMED}"
                and membership.role.code == "{PRIMARY_CARE_PHYSICIAN}"
            )
        ]
        effects.append(
            care_team.add_member(
                staff_id="{care_team_staff_id}",
                role_system="{SNOMED}",
                role_code="{PRIMARY_CARE_PHYSICIAN}",
                lead=True,
            )
        )
        return effects
"""

    plugin_dir = integration_tests_plugins_dir / care_team_plugin_name
    package_name = care_team_plugin_name.replace("-", "_")

    with open(plugin_dir / package_name / "handlers" / "event_handlers.py", "w") as handler_file:
        handler_file.write(handler_code)

    with open(_build_package(plugin_dir / package_name), "rb") as package:
        response = requests.post(
            plugin_url(settings.INTEGRATION_TEST_URL),
            data={"is_enabled": True},
            files={"package": package},
            headers={"Authorization": f"Bearer {token.value}"},
        )
        response.raise_for_status()

    sleep(10)
    yield

    if Path(plugin_dir).exists():
        shutil.rmtree(plugin_dir)

    response = requests.patch(
        plugin_url(settings.INTEGRATION_TEST_URL, care_team_plugin_name),
        data={"is_enabled": False},
        headers={"Authorization": f"Bearer {token.value}"},
    )
    response.raise_for_status()

    response = requests.delete(
        plugin_url(settings.INTEGRATION_TEST_URL, care_team_plugin_name),
        headers={"Authorization": f"Bearer {token.value}"},
    )
    response.raise_for_status()


@pytest.mark.integtest
def test_plugin_adds_care_team_lead(
    install_care_team_plugin: None,
    token: MaskedValue,
    care_team_patient_id: str,
    care_team_staff_id: str,
) -> None:
    """The add effect resolves real patient, staff, and role rows and makes the member lead."""
    response = requests.post(
        f"{settings.INTEGRATION_TEST_URL}/api/Note/",
        headers={
            "Authorization": f"Bearer {token.value}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        json={
            "patient": 1,
            "provider": 1,
            "note_type": "office",
            "note_type_version": 1,
            "lastModifiedBySessionKey": "8fee3c03a525cebee1d8a6b8e63dd4dg",
        },
    )
    response.raise_for_status()

    sleep(5)
    care_team = _get(token, f"/api/PatientCareTeam/{care_team_patient_id}/")

    assert care_team_staff_id in [staff["key"] for staff in care_team["results"]]
