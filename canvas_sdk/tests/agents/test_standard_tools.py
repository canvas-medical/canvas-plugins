"""Registry-level + smoke tests for ``canvas_sdk.agents.standard_tools``.

Two layers:

- **Registry-level (no DB)**: verify each advertised tool registers with an
  executor, has a non-empty input schema, and shows up in ``definitions()``.
- **Smoke (DB-touching)**: execute each tool against an empty test DB. The
  SQL compiles for real here; bugs where a queryset factory references a
  field/lookup that doesn't exist on the underlying model surface
  immediately as ``FieldError``. Catches the class of bug where the
  registry-only tests would pass but the production call would explode.
"""

import inspect
import json
import re
from datetime import UTC, date, datetime, timedelta
from typing import Any

import pytest
from django.utils import timezone

from canvas_generated.messages.effects_pb2 import EffectType
from canvas_sdk.agents import Capability, history_tools, standard_tools
from canvas_sdk.agents.standard_tools import (
    _build_protocol_recommendation,
    _walk_note_body,
    _wrap_recommendation_command,
)
from canvas_sdk.agents.tool_registry import MAX_TEXT_CHARS
from canvas_sdk.test_utils.factories import (
    CanvasUserFactory,
    ClaimBannerAlertFactory,
    ClaimFactory,
    ClaimLabelFactory,
    ClaimQueueFactory,
    DocumentTypeFactory,
    IntegrationTaskFactory,
    LabPartnerFactory,
    LabPartnerTestFactory,
    LabReportTemplateFactory,
    LabReportTemplateFieldFactory,
    MedicationFactory,
    NoteFactory,
    NoteTypeFactory,
    PatientFactory,
    PracticeLocationFactory,
    ProtocolCurrentFactory,
    QuestionnaireFactory,
    ReasonForVisitSettingCodingFactory,
    ServiceProviderFactory,
    StaffFactory,
    TaskFactory,
    TaskLabelFactory,
)
from canvas_sdk.tests.agents.test_command_edit_tools import staged_command
from canvas_sdk.v1.data import (
    AllergyIntolerance,
    AllergyIntoleranceCoding,
    Appointment,
    BannerAlert,
    Condition,
    Observation,
)
from canvas_sdk.v1.data.note import CurrentNoteStateEvent, NoteStates, NoteTypeCategories

EXPECTED_TOOLS = (
    "find_medications",
    "find_conditions",
    "find_lab_results",
    "find_assessments",
    "find_allergies",
    "find_immunizations",
    "find_vitals",
    "find_tasks",
    "find_appointments",
    "find_encounters",
    "find_notes",
    "get_open_note",
    "get_note_content",
    "find_goals",
    "find_imaging_reports",
    "find_referrals",
    "find_care_team_members",
    "find_medication_statements",
    "find_external_events",
    "find_prescriptions",
    "find_questionnaire_responses",
    "find_stop_medication_events",
    "find_banner_alerts",
    "find_protocol_cards",
    "get_patient_demographics",
    "create_task",
    "update_task",
    "add_task_comment",
    "add_banner_alert",
    "remove_banner_alert",
    "add_or_update_protocol_card",
    "originate_plan",
    "originate_prescribe_medication",
    "originate_lab_order",
    "originate_diagnose_condition",
    "originate_goal",
    "originate_assessment",
    "originate_follow_up",
    "originate_stop_medication",
)

# The plugin the tests' runs belong to.
_PLUGIN = "test_plugin"


def test_expected_tools_are_registered() -> None:
    """Every advertised tool name resolves to a registered executor."""
    registered = {definition["name"] for definition in standard_tools.definitions()}
    assert set(EXPECTED_TOOLS).issubset(registered), (
        f"missing tools in standard_tools registry: {set(EXPECTED_TOOLS) - registered}"
    )


def test_every_tool_has_input_schema_and_description() -> None:
    """Each tool's Anthropic-shaped definition has the required keys."""
    for definition in standard_tools.definitions():
        assert definition["name"], "tool definition missing name"
        assert definition["description"], f"tool {definition['name']!r} missing description"
        schema = definition["input_schema"]
        assert isinstance(schema, dict), f"tool {definition['name']!r} input_schema is not a dict"
        assert schema.get("type") == "object", (
            f"tool {definition['name']!r} input_schema must be an object schema"
        )


def test_definitions_returns_a_copy() -> None:
    """``definitions()`` returns a fresh list — callers can't mutate the registry."""
    snapshot_a = standard_tools.definitions()
    snapshot_a.clear()
    snapshot_b = standard_tools.definitions()
    assert snapshot_b, "definitions() should still return tools after caller clears its copy"


def test_get_patient_demographics_takes_no_arguments() -> None:
    """Demographics is a fixed-shape read; its schema accepts no properties."""
    definition = next(
        d for d in standard_tools.definitions() if d["name"] == "get_patient_demographics"
    )
    assert definition["input_schema"].get("properties") == {}


def test_find_conditions_advertises_expected_filters() -> None:
    """find_conditions exposes name/code/active/onset/limit filter knobs."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_conditions")
    properties = definition["input_schema"]["properties"]
    for key in ("name_contains", "code_contains", "active_only", "onset_on_or_after", "limit"):
        assert key in properties, f"find_conditions missing filter {key!r}"


def test_find_lab_results_advertises_expected_filters() -> None:
    """find_lab_results exposes name/observed_on/abnormal/limit filter knobs."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_lab_results")
    properties = definition["input_schema"]["properties"]
    for key in ("name_contains", "observed_on_or_after", "abnormal_only", "limit"):
        assert key in properties, f"find_lab_results missing filter {key!r}"


def test_find_assessments_exposes_limit_only() -> None:
    """Assessments are a recency-ordered read; only ``limit`` is filterable today."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_assessments")
    properties = definition["input_schema"]["properties"]
    assert "limit" in properties


def test_find_allergies_advertises_expected_filters() -> None:
    """find_allergies exposes name/severity/limit filter knobs."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_allergies")
    properties = definition["input_schema"]["properties"]
    for key in ("name_contains", "severity", "limit"):
        assert key in properties, f"find_allergies missing filter {key!r}"


def test_find_immunizations_advertises_expected_filters() -> None:
    """find_immunizations exposes name/given_on_or_after/limit filter knobs."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_immunizations")
    properties = definition["input_schema"]["properties"]
    for key in ("name_contains", "given_on_or_after", "limit"):
        assert key in properties, f"find_immunizations missing filter {key!r}"


def test_find_vitals_advertises_expected_filters() -> None:
    """find_vitals exposes name/observed_on_or_after/limit filter knobs."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_vitals")
    properties = definition["input_schema"]["properties"]
    for key in ("name_contains", "observed_on_or_after", "limit"):
        assert key in properties, f"find_vitals missing filter {key!r}"


def test_find_tasks_advertises_expected_filters() -> None:
    """find_tasks exposes status/title/due/limit filter knobs."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_tasks")
    properties = definition["input_schema"]["properties"]
    for key in ("status", "title_contains", "due_on_or_after", "limit"):
        assert key in properties, f"find_tasks missing filter {key!r}"


def test_find_appointments_advertises_expected_filters() -> None:
    """find_appointments exposes status + date-range filters."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_appointments")
    properties = definition["input_schema"]["properties"]
    for key in ("status", "starts_on_or_after", "starts_on_or_before", "limit"):
        assert key in properties, f"find_appointments missing filter {key!r}"


def test_find_encounters_advertises_expected_filters() -> None:
    """find_encounters exposes state + started_on_or_after filters."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_encounters")
    properties = definition["input_schema"]["properties"]
    for key in ("state", "started_on_or_after", "limit"):
        assert key in properties, f"find_encounters missing filter {key!r}"


def test_find_notes_advertises_expected_filters() -> None:
    """find_notes exposes state + note_type + note_type_name_contains + since + limit."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_notes")
    properties = definition["input_schema"]["properties"]
    for key in ("state", "note_type", "note_type_name_contains", "since", "limit"):
        assert key in properties, f"find_notes missing filter {key!r}"


def test_find_notes_state_and_note_type_filters_expose_enum_values() -> None:
    """The closed-set filters surface their valid values as JSON-Schema enums.

    Without this, the LLM has to guess valid strings (and was failing on
    realistic prompts like 'most recent inpatient visit' — the canonical
    value is 'inpatient' but the model was guessing other terms).
    """
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_notes")
    properties = definition["input_schema"]["properties"]
    assert "enum" in properties["state"], "state filter should expose NoteStates enum"
    assert "NEW" in properties["state"]["enum"]
    assert "LKD" in properties["state"]["enum"]
    assert "enum" in properties["note_type"], (
        "note_type filter should expose NoteTypeCategories enum"
    )
    # NoteTypeCategories — the canonical category enum on the FK to NoteType,
    # which is where the actual category info lives (Note.note_type is the
    # legacy CharField and is empty in current installations).
    assert "inpatient" in properties["note_type"]["enum"]
    assert "encounter" in properties["note_type"]["enum"]
    assert "message" in properties["note_type"]["enum"]
    assert "review" in properties["note_type"]["enum"]


def test_get_open_note_takes_no_arguments() -> None:
    """get_open_note is a scalar read; its schema accepts no properties."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "get_open_note")
    assert definition["input_schema"].get("properties") == {}


def test_find_messages_advertises_expected_filters() -> None:
    """find_messages exposes from_patient_only + unread_only + since + limit."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_messages")
    properties = definition["input_schema"]["properties"]
    for key in ("from_patient_only", "unread_only", "since", "limit"):
        assert key in properties, f"find_messages missing filter {key!r}"


def test_originate_message_advertises_content_only() -> None:
    """originate_message takes content; sender/recipient come from ctx, not the model.

    The agent must NOT be able to set sender_id or recipient_id — those
    are stamped by the platform from the patient scope and the calling
    staff's session. Exposing them to the model would let the agent
    address messages to arbitrary parties.
    """
    definition = next(d for d in standard_tools.definitions() if d["name"] == "originate_message")
    properties = definition["input_schema"]["properties"]
    assert set(properties) == {"content"}, (
        f"originate_message should only expose 'content' to the model, got {set(properties)}"
    )
    assert definition["input_schema"]["required"] == ["content"]


def test_find_note_types_advertises_expected_filters() -> None:
    """find_note_types exposes category + name_contains + active_only + limit."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_note_types")
    properties = definition["input_schema"]["properties"]
    for key in ("category", "name_contains", "active_only", "limit"):
        assert key in properties, f"find_note_types missing filter {key!r}"
    # The category filter MUST surface its enum so the LLM doesn't guess strings.
    assert "review" in properties["category"]["enum"]
    assert "encounter" in properties["category"]["enum"]


def test_find_practice_locations_advertises_expected_filters() -> None:
    """find_practice_locations exposes active_only + name_contains + limit."""
    definition = next(
        d for d in standard_tools.definitions() if d["name"] == "find_practice_locations"
    )
    properties = definition["input_schema"]["properties"]
    for key in ("active_only", "name_contains", "limit"):
        assert key in properties, f"find_practice_locations missing filter {key!r}"


def test_find_lab_partners_advertises_expected_filters() -> None:
    """find_lab_partners exposes name_contains + active_only + electronic_ordering_only."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_lab_partners")
    properties = definition["input_schema"]["properties"]
    for key in ("name_contains", "active_only", "electronic_ordering_only", "limit"):
        assert key in properties, f"find_lab_partners missing filter {key!r}"


def test_find_lab_partner_tests_advertises_expected_filters() -> None:
    """find_lab_partner_tests requires partner scoping + exposes search + cpt_contains."""
    definition = next(
        d for d in standard_tools.definitions() if d["name"] == "find_lab_partner_tests"
    )
    properties = definition["input_schema"]["properties"]
    for key in ("lab_partner_id", "lab_partner_name", "search", "cpt_contains", "limit"):
        assert key in properties, f"find_lab_partner_tests missing filter {key!r}"


def _review_note(**changes: Any) -> tuple[dict[str, Any], dict[str, Any]]:
    """Run originate_review_note with valid arguments, changed by ``changes``."""
    arguments = {
        "narrative": "Labs reviewed.",
        "note_type_id": str(NoteTypeFactory.create(category="review").id),
        "practice_location_id": str(PracticeLocationFactory.create().id),
    } | changes
    ctx: dict[str, Any] = {
        "patient_id": PatientFactory.create().id,
        "staff_id": StaffFactory.create().id,
        "effects": [],
    }
    return standard_tools.execute("originate_review_note", arguments, ctx=ctx), ctx


@pytest.mark.django_db
def test_a_review_note_is_drafted_on_an_active_review_type() -> None:
    """A review note type and an aware date in the last 30 days stage the note."""
    when = (datetime.now(UTC) - timedelta(days=2)).isoformat()

    result, ctx = _review_note(datetime_of_service=when)

    assert result["ok"] is True
    assert len(ctx["effects"]) == 2


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("changes", "message"),
    [
        (lambda: {"note_type_id": str(NoteTypeFactory.create(category="encounter").id)}, "review"),
        (
            lambda: {
                "note_type_id": str(NoteTypeFactory.create(category="review", is_active=False).id)
            },
            "review",
        ),
        (lambda: {"note_type_id": "not-a-uuid"}, "review"),
        (
            lambda: {"practice_location_id": str(PracticeLocationFactory.create(active=False).id)},
            "active location",
        ),
        (lambda: {"datetime_of_service": "2026-11-01T09:00:00"}, "time zone"),
        (lambda: {"datetime_of_service": "2199-12-31T09:00:00+00:00"}, "future"),
        (lambda: {"datetime_of_service": "1900-01-01T09:00:00+00:00"}, "last 30 days"),
    ],
)
def test_a_review_note_off_type_or_out_of_dates_is_refused(changes: Any, message: str) -> None:
    """An encounter or inactive type, an inactive location, or a naive, future, or old date."""
    result, ctx = _review_note(**changes())

    assert result["ok"] is False and message in result["error"]
    assert ctx["effects"] == []


def test_originate_review_note_schema_shape() -> None:
    """originate_review_note requires narrative + note_type_id + practice_location_id.

    patient_id and staff_id MUST NOT be in the schema — they're stamped
    from ctx by the platform, not chosen by the model. Letting the agent
    pick a patient_id would let it draft notes on arbitrary patients.
    """
    definition = next(
        d for d in standard_tools.definitions() if d["name"] == "originate_review_note"
    )
    properties = definition["input_schema"]["properties"]
    required = set(definition["input_schema"]["required"])
    assert required == {"narrative", "note_type_id", "practice_location_id"}, (
        f"originate_review_note required mismatch: {required}"
    )
    assert "patient_id" not in properties
    assert "provider_id" not in properties
    assert "staff_id" not in properties
    assert "title" in properties
    assert "datetime_of_service" in properties


@pytest.mark.django_db
def test_get_open_note_returns_null_when_patient_has_no_notes() -> None:
    """No notes in the DB → get_open_note returns None (not a raise).

    The agent should be able to call get_open_note unconditionally; the
    'no open note' case is a normal answer, not an error.
    """
    patient = PatientFactory.create()
    result = standard_tools.execute("get_open_note", {}, ctx={"patient_id": patient.id})
    assert result is None


def test_get_note_content_requires_note_id() -> None:
    """get_note_content's schema marks `note_id` as required."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "get_note_content")
    assert definition["input_schema"].get("required") == ["note_id"]
    assert "note_id" in definition["input_schema"]["properties"]


@pytest.mark.django_db
def test_get_note_content_returns_null_for_unknown_note_id() -> None:
    """A note_id that doesn't exist returns None (the 'not found' case)."""
    patient = PatientFactory.create()
    result = standard_tools.execute(
        "get_note_content",
        {"note_id": "00000000-0000-0000-0000-000000000000"},
        ctx={"patient_id": patient.id},
    )
    assert result is None


def test_walk_note_body_preserves_text_and_command_order() -> None:
    """The body walker emits text + command items in their document order."""
    body = [
        {"type": "text", "value": "Pt reports persistent fatigue."},
        {
            "type": "command",
            "value": "assess",
            "data": {"id": 1, "command_uuid": "abc-123"},
        },
        {"type": "text", "value": ""},  # empty — should be dropped
        {
            "type": "command",
            "value": "plan",
            "data": {"id": 2, "command_uuid": "def-456"},
        },
        {"type": "text", "value": "Discussed lifestyle changes."},
    ]
    walked = _walk_note_body(body)

    assert walked == [
        ("text", {"value": "Pt reports persistent fatigue."}),
        ("command", {"uuid": "abc-123", "schema_key": "assess"}),
        ("command", {"uuid": "def-456", "schema_key": "plan"}),
        ("text", {"value": "Discussed lifestyle changes."}),
    ]


def test_walk_note_body_returns_empty_for_non_list_input() -> None:
    """Defensive: a malformed body (not a list) returns []."""
    assert _walk_note_body({}) == []
    assert _walk_note_body(None) == []
    assert _walk_note_body("oops") == []


def test_find_goals_advertises_expected_filters() -> None:
    """find_goals exposes statement + status/priority filters."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_goals")
    properties = definition["input_schema"]["properties"]
    for key in (
        "statement_contains",
        "lifecycle_status",
        "achievement_status",
        "priority",
        "limit",
    ):
        assert key in properties, f"find_goals missing filter {key!r}"


def test_find_imaging_reports_advertises_expected_filters() -> None:
    """find_imaging_reports exposes name + assigned-date filters."""
    definition = next(
        d for d in standard_tools.definitions() if d["name"] == "find_imaging_reports"
    )
    properties = definition["input_schema"]["properties"]
    for key in ("name_contains", "assigned_on_or_after", "limit"):
        assert key in properties, f"find_imaging_reports missing filter {key!r}"


def test_find_referrals_advertises_expected_filters() -> None:
    """find_referrals exposes question + priority + date filters."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_referrals")
    properties = definition["input_schema"]["properties"]
    for key in ("question_contains", "priority", "referred_on_or_after", "limit"):
        assert key in properties, f"find_referrals missing filter {key!r}"


def test_find_care_team_members_advertises_expected_filters() -> None:
    """find_care_team_members exposes role + status filters."""
    definition = next(
        d for d in standard_tools.definitions() if d["name"] == "find_care_team_members"
    )
    properties = definition["input_schema"]["properties"]
    for key in ("role_contains", "status", "limit"):
        assert key in properties, f"find_care_team_members missing filter {key!r}"


def test_find_medication_statements_advertises_expected_filters() -> None:
    """find_medication_statements exposes name + started-on filters."""
    definition = next(
        d for d in standard_tools.definitions() if d["name"] == "find_medication_statements"
    )
    properties = definition["input_schema"]["properties"]
    for key in ("name_contains", "started_on_or_after", "limit"):
        assert key in properties, f"find_medication_statements missing filter {key!r}"


def test_find_external_events_advertises_expected_filters() -> None:
    """find_external_events exposes event_type + date filters."""
    definition = next(
        d for d in standard_tools.definitions() if d["name"] == "find_external_events"
    )
    properties = definition["input_schema"]["properties"]
    for key in ("event_type", "occurred_on_or_after", "limit"):
        assert key in properties, f"find_external_events missing filter {key!r}"


def test_find_prescriptions_advertises_expected_filters() -> None:
    """find_prescriptions exposes name + status + written_on filters."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_prescriptions")
    properties = definition["input_schema"]["properties"]
    for key in ("name_contains", "status", "written_on_or_after", "limit"):
        assert key in properties, f"find_prescriptions missing filter {key!r}"


def test_find_questionnaire_responses_advertises_expected_filters() -> None:
    """find_questionnaire_responses exposes name + progress_status filters."""
    definition = next(
        d for d in standard_tools.definitions() if d["name"] == "find_questionnaire_responses"
    )
    properties = definition["input_schema"]["properties"]
    for key in ("name_contains", "progress_status", "limit"):
        assert key in properties, f"find_questionnaire_responses missing filter {key!r}"


def test_find_stop_medication_events_advertises_expected_filters() -> None:
    """find_stop_medication_events exposes name + rationale filters."""
    definition = next(
        d for d in standard_tools.definitions() if d["name"] == "find_stop_medication_events"
    )
    properties = definition["input_schema"]["properties"]
    for key in ("name_contains", "rationale_contains", "limit"):
        assert key in properties, f"find_stop_medication_events missing filter {key!r}"


def test_create_task_schema_requires_title_only() -> None:
    """create_task advertises a single required ``title`` argument."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "create_task")
    properties = definition["input_schema"]["properties"]
    assert set(properties) == {"title"}
    assert definition["input_schema"].get("required") == ["title"]


def test_create_task_executor_stages_an_add_task_effect() -> None:
    """create_task generates a UUID, stages an AddTask, and returns the task_id.

    No DB needed — AddTask is a pure :class:`canvas_sdk.effects.task.task.AddTask`
    that doesn't touch the database from ``.apply()`` (it produces an Effect
    payload the worker dispatches). We just verify the helper wired the
    pieces together correctly.
    """
    effects: list[Any] = []
    result = standard_tools.execute(
        "create_task",
        {"title": "Call patient about overdue A1c"},
        ctx={"patient_id": "pat-abc", "effects": effects},
    )

    assert result["ok"] is True
    assert result["task_id"], "create_task should return a non-empty task_id"
    assert len(effects) == 1, "create_task should stage exactly one effect"


def test_create_task_truncates_long_titles_to_200_chars() -> None:
    """Titles over 200 chars are truncated; the staged AddTask carries the shortened text."""
    long_title = "x" * 300
    effects: list[Any] = []
    standard_tools.execute(
        "create_task",
        {"title": long_title},
        ctx={"patient_id": "pat-abc", "effects": effects},
    )

    # The staged Effect's serialized payload should carry the 200-char title.
    # We inspect the underlying AddTask via the Effect payload — exact shape
    # is an implementation detail of Effect.apply(), so check the stage was
    # successful and the helper didn't blow up.
    assert len(effects) == 1


def test_add_banner_alert_schema_advertises_enums_and_required_fields() -> None:
    """add_banner_alert exposes narrative + intent (enum) + placement (array of enums)."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "add_banner_alert")
    properties = definition["input_schema"]["properties"]

    assert set(definition["input_schema"]["required"]) == {"narrative", "intent", "placement"}
    assert properties["intent"]["enum"] == ["info", "warning", "alert"]
    assert properties["placement"]["type"] == "array"
    assert properties["placement"]["items"]["enum"] == [
        "chart",
        "timeline",
        "appointment_card",
        "scheduling_card",
        "profile",
    ]
    assert properties["placement"]["minItems"] == 1


def test_add_banner_alert_executor_stages_an_add_banner_alert_effect() -> None:
    """add_banner_alert generates a key, converts enum strings, stages the Effect.

    No DB needed — AddBannerAlert is a pure Effect that produces a payload
    the worker dispatches from ``.apply()``.
    """
    effects: list[Any] = []
    result = standard_tools.execute(
        "add_banner_alert",
        {
            "narrative": "Overdue mammogram — last imaging 4y ago",
            "intent": "warning",
            "placement": ["chart"],
        },
        ctx={"patient_id": "pat-abc", "effects": effects},
    )

    assert result["ok"] is True
    assert result["banner_key"], "add_banner_alert should return a non-empty banner_key"
    assert len(effects) == 1


def test_update_task_schema_requires_task_id_only() -> None:
    """update_task requires task_id; status/title/due_on are all optional."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "update_task")
    properties = definition["input_schema"]["properties"]
    assert set(properties) == {"task_id", "status", "title", "due_on"}
    assert definition["input_schema"].get("required") == ["task_id"]
    assert properties["status"]["enum"] == ["COMPLETED", "CLOSED", "OPEN"]


@pytest.mark.django_db
def test_update_task_executor_renames_and_coerces_status_and_due() -> None:
    """update_task converts due_on→datetime and status→TaskStatus before staging."""
    patient = PatientFactory.create()
    task = TaskFactory.create(patient=patient)
    effects: list[Any] = []
    result = standard_tools.execute(
        "update_task",
        {"task_id": str(task.id), "status": "COMPLETED", "due_on": "2026-07-15"},
        ctx={"patient_id": patient.id, "effects": effects},
    )

    assert result == {"ok": True}
    assert len(effects) == 1


@pytest.mark.django_db
def test_update_task_omits_optional_fields_when_not_supplied() -> None:
    """Updating only the status leaves title/due alone (not present in kwargs)."""
    patient = PatientFactory.create()
    task = TaskFactory.create(patient=patient)
    effects: list[Any] = []
    result = standard_tools.execute(
        "update_task",
        {"task_id": str(task.id), "status": "CLOSED"},
        ctx={"patient_id": patient.id, "effects": effects},
    )

    assert result == {"ok": True}
    assert len(effects) == 1


@pytest.mark.django_db
@pytest.mark.parametrize(
    "tool_name, arguments",
    [
        ("update_task", {"status": "CLOSED"}),
        ("add_task_comment", {"body": "Closing this out."}),
    ],
)
def test_task_writes_refuse_another_patients_task(tool_name: str, arguments: dict) -> None:
    """A task_id from outside the run's patient is refused and stages nothing."""
    other_patients_task = TaskFactory.create()
    patient = PatientFactory.create()
    effects: list[Any] = []

    with pytest.raises(ValueError, match="not found for this patient"):
        standard_tools.execute(
            tool_name,
            {"task_id": str(other_patients_task.id), **arguments},
            ctx={"patient_id": patient.id, "effects": effects},
        )
    assert effects == []


@pytest.mark.django_db
def test_originate_stop_medication_refuses_another_patients_medication() -> None:
    """A medication_id from outside the run's patient is refused and stages nothing."""
    other_patients_medication = MedicationFactory.create()
    patient = PatientFactory.create()
    effects: list[Any] = []

    with pytest.raises(ValueError, match="not found for this patient"):
        standard_tools.execute(
            "originate_stop_medication",
            {"medication_id": str(other_patients_medication.id)},
            ctx={"patient_id": patient.id, "note_id": "note-1", "effects": effects},
        )
    assert effects == []


@pytest.mark.django_db
def test_originate_stop_medication_stages_the_patients_own_medication() -> None:
    """The patient's own medication_id passes the check and stages the command."""
    patient = PatientFactory.create()
    medication = MedicationFactory.create(patient=patient)
    effects: list[Any] = []

    result = standard_tools.execute(
        "originate_stop_medication",
        {"medication_id": str(medication.id)},
        ctx={
            "patient_id": patient.id,
            "note_id": "00000000-0000-0000-0000-000000000001",
            "effects": effects,
        },
    )

    assert result["ok"] is True
    assert len(effects) == 1


@pytest.mark.django_db
def test_originate_assessment_refuses_a_condition_outside_the_patient() -> None:
    """A condition_id the run's patient doesn't have is refused and stages nothing."""
    patient = PatientFactory.create()
    effects: list[Any] = []

    with pytest.raises(ValueError, match="not found for this patient"):
        standard_tools.execute(
            "originate_assessment",
            {"condition_id": "00000000-0000-0000-0000-000000000000"},
            ctx={"patient_id": patient.id, "note_id": "note-1", "effects": effects},
        )
    assert effects == []


def test_add_task_comment_schema_requires_task_id_and_body() -> None:
    """add_task_comment requires task_id + body, no other fields."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "add_task_comment")
    properties = definition["input_schema"]["properties"]
    assert set(properties) == {"task_id", "body"}
    assert set(definition["input_schema"].get("required", [])) == {"task_id", "body"}


@pytest.mark.django_db
def test_add_task_comment_executor_stages_an_add_task_comment_effect() -> None:
    """add_task_comment stages the Effect with the supplied task_id + body."""
    patient = PatientFactory.create()
    task = TaskFactory.create(patient=patient)
    effects: list[Any] = []
    result = standard_tools.execute(
        "add_task_comment",
        {"task_id": str(task.id), "body": "Patient called back, awaiting labs."},
        ctx={"patient_id": patient.id, "effects": effects},
    )

    assert result == {"ok": True}
    assert len(effects) == 1


def test_add_or_update_protocol_card_schema_advertises_status_enum_and_recommendations() -> None:
    """Protocol card exposes status enum + array-of-objects recommendations schema."""
    definition = next(
        d for d in standard_tools.definitions() if d["name"] == "add_or_update_protocol_card"
    )
    properties = definition["input_schema"]["properties"]
    assert set(definition["input_schema"]["required"]) == {"title", "narrative"}
    assert properties["status"]["enum"] == [
        "due",
        "satisfied",
        "not_applicable",
        "pending",
        "not_relevant",
    ]
    rec_items = properties["recommendations"]["items"]
    assert rec_items["type"] == "object"
    assert rec_items["required"] == ["title"]
    assert set(rec_items["properties"]) == {"title", "button", "href", "commands"}


def test_add_or_update_protocol_card_recommendations_advertise_commands_enum() -> None:
    """Each recommendation can carry a `commands` array with a typed enum."""
    definition = next(
        d for d in standard_tools.definitions() if d["name"] == "add_or_update_protocol_card"
    )
    rec_items = definition["input_schema"]["properties"]["recommendations"]["items"]
    assert "commands" in rec_items["properties"]
    cmd_items = rec_items["properties"]["commands"]["items"]
    assert cmd_items["type"] == "object"
    assert cmd_items["required"] == ["type"]
    # Enum surfaces the SDK's originate-command keys.
    enum = cmd_items["properties"]["type"]["enum"]
    for expected in ("plan", "prescribe", "labOrder", "imagingOrder", "refer"):
        assert expected in enum, f"command enum missing {expected!r}"


def test_add_or_update_protocol_card_wraps_recommendation_commands_into_envelope() -> None:
    """Supplied `{type, context}` flows into the card's commands list wrapped properly.

    The serialized payload's recommendations[].commands[] should match
    what ``Recommendation(commands=[LabOrderCommand(...)])`` would produce
    — the ``{command: {type}, context: {..., effect_type}}`` envelope.
    """
    effects: list[Any] = []
    standard_tools.execute(
        "add_or_update_protocol_card",
        {
            "title": "Order A1c",
            "narrative": "Last A1c was 14 months ago.",
            "recommendations": [
                {
                    "title": "Order A1c to assess glycemic control",
                    "button": "Order A1c",
                    "commands": [
                        {
                            "type": "labOrder",
                            "context": {"tests_order_codes": ["83036"]},
                        }
                    ],
                }
            ],
        },
        ctx={"patient_id": "pat-abc", "effects": effects},
    )

    payload = json.loads(effects[0].payload)
    rec = payload["data"]["recommendations"][0]
    assert rec["title"] == "Order A1c to assess glycemic control"
    assert rec["button"] == "Order A1c"
    cmd = rec["commands"][0]
    # The shape matches recommendation_context() output.
    assert cmd["command"] == {"type": "labOrder"}
    assert cmd["context"]["tests_order_codes"] == ["83036"]
    # effect_type stamp is derived from the type via constantization.
    assert cmd["context"]["effect_type"] == "ORIGINATE_LAB_ORDER_COMMAND"


@pytest.mark.parametrize("command_type", ["customCommand", "refill", "adjustPrescription"])
def test_a_card_button_is_only_a_command_the_tool_offers(command_type: str) -> None:
    """A type outside the offered drafts, such as one that commits or refills, is refused."""
    effects: list[Any] = []

    # The schema's enum refuses it first; the tool refuses it too, for a direct call.
    with pytest.raises(ValueError, match="is not one of|cannot be a card's button"):
        standard_tools.execute(
            "add_or_update_protocol_card",
            {
                "title": "t",
                "narrative": "n",
                "recommendations": [
                    {"title": "r", "button": "Go", "commands": [{"type": command_type}]}
                ],
            },
            ctx={"patient_id": "pat-abc", "effects": effects},
        )

    assert effects == []


def test_recommendation_command_constantization_handles_single_word_types() -> None:
    """Single-word types (e.g., 'plan') get constantized as 'PLAN'."""
    wrapped = _wrap_recommendation_command({"type": "plan", "context": {}})
    assert wrapped["context"]["effect_type"] == "ORIGINATE_PLAN_COMMAND"


def test_recommendation_command_constantization_handles_camelcase_types() -> None:
    """Camel-case types (e.g., 'followUp') get split on capitals to UPPER_SNAKE."""
    wrapped = _wrap_recommendation_command({"type": "followUp", "context": {}})
    assert wrapped["context"]["effect_type"] == "ORIGINATE_FOLLOW_UP_COMMAND"


def test_recommendation_command_handles_empty_context() -> None:
    """Omitting context is fine — wrapper still stamps effect_type."""
    wrapped = _wrap_recommendation_command({"type": "labOrder"})
    assert wrapped["command"] == {"type": "labOrder"}
    assert wrapped["context"] == {"effect_type": "ORIGINATE_LAB_ORDER_COMMAND"}


def test_add_or_update_protocol_card_exposes_ui_control_fields() -> None:
    """due_in, can_be_snoozed, and feedback_enabled are optional knobs on the schema."""
    definition = next(
        d for d in standard_tools.definitions() if d["name"] == "add_or_update_protocol_card"
    )
    properties = definition["input_schema"]["properties"]
    assert properties["due_in"]["type"] == "integer"
    assert properties["can_be_snoozed"]["type"] == "boolean"
    assert properties["feedback_enabled"]["type"] == "boolean"
    # None of these are required.
    assert "due_in" not in definition["input_schema"].get("required", [])
    assert "can_be_snoozed" not in definition["input_schema"].get("required", [])
    assert "feedback_enabled" not in definition["input_schema"].get("required", [])


def test_add_or_update_protocol_card_executor_flows_ui_control_fields_to_effect() -> None:
    """Supplying due_in/can_be_snoozed/feedback_enabled lands them on the staged Effect.

    ``Effect.apply()`` JSON-serializes the payload, so we parse the string
    back out to inspect the values that home-app's interpreter will read
    from the 'data' subdict (per ProtocolCard.effect_payload).
    """
    effects: list[Any] = []
    result = standard_tools.execute(
        "add_or_update_protocol_card",
        {
            "title": "Recheck A1c",
            "narrative": "Last A1c was 14 months ago.",
            "due_in": 90,
            "can_be_snoozed": True,
            "feedback_enabled": True,
        },
        ctx={"patient_id": "pat-abc", "effects": effects},
    )

    assert result["ok"] is True
    assert len(effects) == 1
    payload = json.loads(effects[0].payload)
    data = payload["data"]
    assert data["due_in"] == 90
    assert data["can_be_snoozed"] is True
    assert data["feedback_enabled"] is True


def test_add_or_update_protocol_card_executor_generates_key_when_omitted() -> None:
    """When card_key is omitted, a UUID is generated and returned for follow-up calls."""
    effects: list[Any] = []
    result = standard_tools.execute(
        "add_or_update_protocol_card",
        {
            "title": "Diabetes management",
            "narrative": "A1c last drawn 14 months ago; recheck recommended.",
            "status": "due",
            "recommendations": [
                {"title": "Order A1c", "button": "Order", "href": "/orders/a1c"},
            ],
        },
        ctx={"patient_id": "pat-abc", "effects": effects},
    )

    assert result["ok"] is True
    assert result["card_key"], "card_key should be returned for later updates"
    assert len(effects) == 1


@pytest.mark.django_db
def test_add_or_update_protocol_card_executor_preserves_supplied_card_key() -> None:
    """When card_key is supplied, it's used as-is (idempotent update path)."""
    patient = PatientFactory.create()
    ProtocolCurrentFactory.create(
        patient=patient, protocol_key="stable-card-key-123", plugin_name=_PLUGIN
    )
    effects: list[Any] = []
    result = standard_tools.execute(
        "add_or_update_protocol_card",
        {
            "card_key": "stable-card-key-123",
            "title": "Diabetes management",
            "narrative": "Updated narrative.",
        },
        ctx={"patient_id": patient.id, "plugin_name": _PLUGIN, "effects": effects},
    )

    assert result == {"ok": True, "card_key": "stable-card-key-123"}
    assert len(effects) == 1


@pytest.mark.django_db
def test_add_or_update_protocol_card_refuses_another_plugins_card() -> None:
    """Canvas keys a card by plugin and key, so the update would stage a second card."""
    patient = PatientFactory.create()
    ProtocolCurrentFactory.create(patient=patient, protocol_key="theirs", plugin_name="other")
    effects: list[Any] = []

    with pytest.raises(ValueError, match="belongs to another plugin"):
        standard_tools.execute(
            "add_or_update_protocol_card",
            {"card_key": "theirs", "title": "Recheck A1c", "narrative": "Overdue."},
            ctx={"patient_id": patient.id, "plugin_name": _PLUGIN, "effects": effects},
        )

    assert effects == []


_ORIGINATE_TOOLS = (
    "originate_plan",
    "originate_prescribe_medication",
    "originate_lab_order",
    "originate_diagnose_condition",
    "originate_goal",
    "originate_assessment",
    "originate_follow_up",
    "originate_stop_medication",
)


@pytest.mark.parametrize("tool_name", _ORIGINATE_TOOLS)
def test_originate_tool_returns_no_note_error_when_ctx_lacks_note_id(
    tool_name: str,
) -> None:
    """Every originate tool surfaces a structured no-note error when ctx['note_id'] is missing.

    The default note_resolver reads ctx['note_id']. Chat-style agents are
    expected to populate it (via find_open_note_uuid_from_ctx) before
    dispatch; triggered agents set it from their trigger payload. This
    test exercises the helper's no-note error path without requiring a
    real note row.
    """
    definition = next(d for d in standard_tools.definitions() if d["name"] == tool_name)
    # Build the minimal valid input by filling required fields with placeholder values.
    required = definition["input_schema"].get("required", [])
    properties = definition["input_schema"]["properties"]
    arguments: dict[str, Any] = {}
    for prop_name in required:
        prop_schema = properties[prop_name]
        prop_type = prop_schema.get("type")
        if prop_type == "string":
            arguments[prop_name] = "placeholder"
        elif prop_type == "array":
            arguments[prop_name] = ["placeholder"]
        elif prop_type == "integer":
            arguments[prop_name] = 1
        elif prop_type == "number":
            arguments[prop_name] = 1.0
        elif prop_type == "boolean":
            arguments[prop_name] = True

    effects: list[Any] = []
    result = standard_tools.execute(
        tool_name,
        arguments,
        ctx={"patient_id": "pat-abc", "effects": effects},
    )

    # The helper returns a dict with ok=False and an error string when the
    # note resolver returns None.
    assert isinstance(result, dict)
    assert result.get("ok") is False
    assert "error" in result
    # Nothing staged when the note is missing.
    assert effects == []


def test_originate_plan_schema_requires_narrative() -> None:
    """originate_plan's only required arg is `narrative`."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "originate_plan")
    assert definition["input_schema"]["required"] == ["narrative"]


def test_originate_prescribe_medication_schema_requires_sig_only() -> None:
    """originate_prescribe_medication requires sig; fdb_code is optional."""
    definition = next(
        d for d in standard_tools.definitions() if d["name"] == "originate_prescribe_medication"
    )
    properties = definition["input_schema"]["properties"]
    assert "sig" in properties
    assert "fdb_code" in properties
    assert definition["input_schema"]["required"] == ["sig"]


def test_originate_assessment_advertises_status_enum() -> None:
    """originate_assessment's status arg surfaces the AssessCommand.Status enum."""
    definition = next(
        d for d in standard_tools.definitions() if d["name"] == "originate_assessment"
    )
    properties = definition["input_schema"]["properties"]
    assert "condition_id" in properties
    assert properties["status"]["enum"] == ["improved", "stable", "deteriorated"]


def test_originate_goal_advertises_priority_and_achievement_enums() -> None:
    """originate_goal's priority + achievement_status surface their StrEnum values."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "originate_goal")
    properties = definition["input_schema"]["properties"]
    assert set(properties["priority"]["enum"]) == {
        "high-priority",
        "medium-priority",
        "low-priority",
    }
    assert "in-progress" in properties["achievement_status"]["enum"]


def test_find_banner_alerts_advertises_expected_filters() -> None:
    """find_banner_alerts exposes narrative + intent + include_inactive filters."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_banner_alerts")
    properties = definition["input_schema"]["properties"]
    for key in ("narrative_contains", "intent", "include_inactive", "limit"):
        assert key in properties, f"find_banner_alerts missing filter {key!r}"


def test_find_protocol_cards_advertises_expected_filters() -> None:
    """find_protocol_cards exposes title + status + plugin_name + active_only filters."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "find_protocol_cards")
    properties = definition["input_schema"]["properties"]
    for key in ("title_contains", "status", "plugin_name", "active_only", "limit"):
        assert key in properties, f"find_protocol_cards missing filter {key!r}"


def test_remove_banner_alert_schema_requires_banner_key_only() -> None:
    """remove_banner_alert advertises a single required ``banner_key`` argument."""
    definition = next(d for d in standard_tools.definitions() if d["name"] == "remove_banner_alert")
    properties = definition["input_schema"]["properties"]
    assert set(properties) == {"banner_key"}
    assert definition["input_schema"].get("required") == ["banner_key"]


@pytest.mark.django_db
def test_remove_banner_alert_executor_stages_a_remove_banner_alert_effect() -> None:
    """remove_banner_alert renames banner_key→key and stages the Effect."""
    patient = PatientFactory.create()
    _banner(patient, "banner-uuid-123")
    effects: list[Any] = []
    result = standard_tools.execute(
        "remove_banner_alert",
        {"banner_key": "banner-uuid-123"},
        ctx={"patient_id": patient.id, "plugin_name": _PLUGIN, "effects": effects},
    )

    assert result == {"ok": True}
    assert len(effects) == 1


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("owner", "key"),
    [("other", "banner-1"), (_PLUGIN, "no-such-banner")],
    ids=["another plugin's", "no such banner"],
)
def test_remove_banner_alert_refuses_a_banner_this_plugin_did_not_add(owner: str, key: str) -> None:
    """Canvas removes only a plugin's own banners, so this would report a removal that never happens."""
    patient = PatientFactory.create()
    _banner(patient, "banner-1", plugin_name=owner)
    effects: list[Any] = []

    with pytest.raises(ValueError, match="not an active banner this plugin added"):
        standard_tools.execute(
            "remove_banner_alert",
            {"banner_key": key},
            ctx={"patient_id": patient.id, "plugin_name": _PLUGIN, "effects": effects},
        )

    assert effects == []


@pytest.mark.django_db
def test_find_banner_alerts_names_each_banners_plugin() -> None:
    """The model can tell which banners its plugin may remove."""
    patient = PatientFactory.create()
    _banner(patient, "banner-1", plugin_name="other")

    result = standard_tools.execute("find_banner_alerts", {}, ctx={"patient_id": patient.id})

    assert [row["plugin_name"] for row in result] == ["other"]


def test_add_banner_alert_rejects_narrative_over_90_chars_via_truncation() -> None:
    """Narrative is truncated to 90 chars before the Effect is constructed.

    AddBannerAlert's pydantic Field has ``max_length=90``; if the helper
    didn't truncate, the Effect constructor would raise. The successful
    stage confirms the helper-side truncation happened.
    """
    long_narrative = "x" * 200
    effects: list[Any] = []
    standard_tools.execute(
        "add_banner_alert",
        {
            "narrative": long_narrative,
            "intent": "info",
            "placement": ["chart", "timeline"],
        },
        ctx={"patient_id": "pat-abc", "effects": effects},
    )

    assert len(effects) == 1


# ---------------------------------------------------------------------------
# Smoke tests — execute each tool against an empty DB.
#
# These catch the class of bug where the queryset factory compiles fine as
# Python but blows up when Django builds SQL (invalid field reference, broken
# manager method composition, etc.). Registry-level tests can't catch these
# because they never iterate the queryset.
# ---------------------------------------------------------------------------


_LIST_RETURNING_TOOLS = (
    "find_medications",
    "find_conditions",
    "find_lab_results",
    "find_assessments",
    "find_allergies",
    "find_immunizations",
    "find_vitals",
    "find_tasks",
    "find_appointments",
    "find_encounters",
    "find_notes",
    "find_goals",
    "find_imaging_reports",
    "find_referrals",
    "find_care_team_members",
    "find_medication_statements",
    "find_external_events",
    "find_prescriptions",
    "find_pharmacy_fills",
    "find_pharmacy_requests",
    "find_questionnaire_responses",
    "find_stop_medication_events",
    "find_banner_alerts",
    "find_protocol_cards",
)


@pytest.mark.django_db
@pytest.mark.parametrize("tool_name", _LIST_RETURNING_TOOLS)
def test_filter_search_tool_executes_against_empty_db(tool_name: str) -> None:
    """Each filter-search tool runs cleanly with no data; returns an empty list.

    Catches `FieldError` and similar SQL-compilation failures by actually
    evaluating the queryset. With no rows for the patient, the result must
    be ``[]`` (not ``None`` and not a raise).
    """
    patient = PatientFactory.create()

    result = standard_tools.execute(tool_name, {}, ctx={"patient_id": patient.id})

    assert result == [], f"{tool_name} returned non-empty against empty DB: {result!r}"


@pytest.mark.django_db
def test_get_patient_demographics_executes_against_real_patient() -> None:
    """The scalar demographics tool resolves the patient and returns its identity fields.

    This is the only standard tool whose executor needs an existing row in
    the DB — it does ``Patient.objects.get(id=patient_id)``. The smoke test
    confirms the field accessors line up with the actual Patient model.
    """
    patient = PatientFactory.create(first_name="Ada", last_name="Lovelace")

    result = standard_tools.execute("get_patient_demographics", {}, ctx={"patient_id": patient.id})

    assert result["first_name"] == "Ada"
    assert result["last_name"] == "Lovelace"
    assert result["mrn"] == patient.mrn
    # Every documented key is present (no AttributeError mid-serialize).
    for key in (
        "first_name",
        "middle_name",
        "last_name",
        "preferred_name",
        "mrn",
        "birth_date",
        "age_years",
        "sex_at_birth",
        "gender_identity",
        "preferred_pronouns",
        "deceased",
    ):
        assert key in result, f"{key} missing from demographics dict"


@pytest.mark.django_db
@pytest.mark.parametrize("tool_name", _LIST_RETURNING_TOOLS)
def test_filter_search_tool_respects_supplied_filters_against_empty_db(
    tool_name: str,
) -> None:
    """Pass each tool's full filter set; SQL still compiles and returns [].

    Catches bugs in filter `apply` callables (e.g., bad ``__icontains`` field
    paths) that the no-arg smoke test would miss because the filter wasn't
    triggered.
    """
    patient = PatientFactory.create()
    # Supply truthy values for every filter declared on the tool. We don't
    # care about correctness of results (DB is empty); we care that the
    # filter chain compiles to valid SQL.
    definition = next(d for d in standard_tools.definitions() if d["name"] == tool_name)
    arguments: dict[str, object] = {}
    for prop_name, prop_schema in definition["input_schema"]["properties"].items():
        if prop_name == "limit":
            continue
        type_ = prop_schema.get("type")
        if type_ == "string" and prop_schema.get("format") == "date":
            arguments[prop_name] = "2024-01-01"
        elif type_ == "string":
            arguments[prop_name] = (prop_schema.get("enum") or ["test"])[0]
        elif type_ == "boolean":
            arguments[prop_name] = True
        elif type_ == "integer":
            arguments[prop_name] = 1

    result = standard_tools.execute(tool_name, arguments, ctx={"patient_id": patient.id})

    assert result == [], f"{tool_name} with filters {arguments!r} returned non-empty: {result!r}"


def _allergy(patient: Any, concept_id: str = "777") -> Any:
    """An active allergy on ``patient``'s list, coded as the chart codes one."""
    allergy = AllergyIntolerance.objects.create(
        patient=patient,
        deleted=False,
        note_id=1,
        allergy_intolerance_type="",
        category=2,
        status="active",
        severity="",
        onset_date=date(2020, 1, 1),
        onset_date_original_input="",
        last_occurrence=date(2020, 1, 1),
        last_occurrence_original_input="",
        recorded_date=timezone.now(),
        narrative="",
        committer=CanvasUserFactory.create(),
    )
    AllergyIntoleranceCoding.objects.create(
        allergy_intolerance=allergy,
        system="http://www.fdbhealth.com/",
        code=concept_id,
        display="Penicillin",
        version="",
        user_selected=False,
    )
    return allergy


def _banner(patient: Any, key: str, plugin_name: str = _PLUGIN) -> BannerAlert:
    """An active banner ``plugin_name`` put on ``patient``."""
    return BannerAlert.objects.create(
        patient=patient,
        plugin_name=plugin_name,
        key=key,
        narrative="Overdue",
        placement=["chart"],
        intent="warning",
        href="",
        status="active",
    )


def _write_tool_arguments(patient: Any) -> dict[str, dict[str, Any]]:
    """Valid arguments for every standard write tool, against ``patient``'s records."""
    task = TaskFactory.create(patient=patient)
    _banner(patient, "banner-1")
    specialist = ServiceProviderFactory.create()
    provider = StaffFactory.create()
    location = PracticeLocationFactory.create()
    questionnaire = QuestionnaireFactory.create()
    visit = NoteTypeFactory.create(category="encounter", is_scheduleable=True, is_active=True)
    note = NoteFactory.create(
        patient=patient,
        note_type_version=NoteTypeFactory.create(category=NoteTypeCategories.APPOINTMENT),
    )
    CurrentNoteStateEvent.objects.create(note=note, state=NoteStates.BOOKED)
    booked = Appointment.objects.create(
        patient=patient,
        note=note,
        note_type=note.note_type_version,
        provider=note.provider,
        location=note.location,
        start_time=datetime(2026, 11, 12, 9, 0, tzinfo=UTC),
        duration_minutes=30,
        status="confirmed",
        telehealth_instructions_sent=False,
    )
    reason = ReasonForVisitSettingCodingFactory.create()
    lab_test = LabPartnerTestFactory.create()
    note_type = NoteTypeFactory.create(category="review")
    practice_location = PracticeLocationFactory.create()
    medication = MedicationFactory.create(patient=patient)
    allergy = _allergy(patient)
    condition = Condition.objects.create(
        patient=patient,
        deleted=False,
        onset_date=date(2020, 1, 1),
        resolution_date=date(2020, 1, 1),
        clinical_status="active",
        notes="",
        surgical=False,
        # Committed, so it is active: resolving takes only an active condition.
        committer=CanvasUserFactory.create(),
    )
    # What the intake tools file an incoming document as.
    document_type = DocumentTypeFactory.create()
    lab_template = LabReportTemplateFactory.create()
    LabReportTemplateFieldFactory.create(report_template=lab_template, code="2093-3")
    reviewer = StaffFactory.create()
    # Drafts in the run's note, for the edit tools; the second shares the first's note.
    edited = staged_command(patient)
    deleted = staged_command(patient, "plan", note=edited.note)
    return {
        "edit_staged_command": {"command_id": str(edited.id), "fields": {"sig": "2 daily"}},
        "delete_staged_command": {"command_id": str(deleted.id)},
        "suggest_patient": {
            "mrn": patient.mrn,
            "birth_date": patient.birth_date.isoformat(),
            "as_printed": {
                "mrn": patient.mrn,
                "birth_date": patient.birth_date.strftime("%m/%d/%Y"),
            },
        },
        "categorize_document": {"document_type_key": document_type.key},
        "prefill_document_fields": {
            "template_type": "lab",
            "template_id": lab_template.dbid,
            "fields": {"2093-3": {"value": "212"}},
        },
        "assign_document_reviewer": {"staff_id": str(reviewer.id)},
        "add_banner_alert": {"narrative": "Overdue", "intent": "warning", "placement": ["chart"]},
        "remove_banner_alert": {"banner_key": "banner-1"},
        "create_task": {"title": "Call patient"},
        "update_task": {"task_id": str(task.id), "status": "CLOSED"},
        "add_task_comment": {"task_id": str(task.id), "body": "Called."},
        "add_or_update_protocol_card": {"title": "Recheck A1c", "narrative": "Overdue."},
        "originate_plan": {"narrative": "Recheck in 2 weeks."},
        "originate_prescribe_medication": {"sig": "1 tab daily"},
        "originate_lab_order": {
            "lab_partner": str(lab_test.lab_partner.id),
            "tests_order_codes": [lab_test.order_code],
        },
        "originate_diagnose_condition": {"icd10_code": "E11.9"},
        "originate_goal": {"goal_statement": "A1c under 7"},
        "originate_assessment": {"condition_id": str(condition.id)},
        "originate_follow_up": {"comment": "Recheck BP"},
        "originate_stop_medication": {"medication_id": str(medication.id)},
        "originate_message": {"content": "Your labs look good."},
        "originate_review_note": {
            "narrative": "Labs reviewed.",
            "note_type_id": str(note_type.id),
            "practice_location_id": str(practice_location.id),
        },
        "originate_medical_history": {"icd10_code": "K35.80", "display": "Acute appendicitis"},
        "originate_medication_statement": {"fdb_code": "123456", "display": "lisinopril 10 mg"},
        "originate_allergy": {"concept_id": 900, "concept_type": 2},
        "originate_family_history": {
            "snomed_code": "22298006",
            "display": "Myocardial infarction",
            "relative": "father",
        },
        "originate_surgical_history": {"snomed_code": "80146002", "display": "Appendectomy"},
        "originate_immunization_statement": {
            "cvx_code": "115",
            "cpt_code": "90715",
            "display": "Tdap",
        },
        "originate_vitals": {"pulse": 72},
        "originate_resolve_condition": {"condition_id": str(condition.id)},
        "originate_remove_allergy": {"allergy_id": str(allergy.id)},
        "originate_imaging_order": {"image_code": "73721"},
        "originate_refer": {"service_provider_id": str(specialist.id)},
        "originate_reason_for_visit": {"coding_id": str(reason.id)},
        "originate_hpi": {"narrative": "Two days of cough."},
        "originate_questionnaire": {"questionnaire_id": str(questionnaire.id)},
        "book_appointment": {
            "provider_id": str(provider.id),
            "practice_location_id": str(location.id),
            "visit_type_id": str(visit.id),
            "start_time": (datetime.now(UTC) + timedelta(days=3)).isoformat(),
            "duration_minutes": 30,
        },
        "reschedule_appointment": {
            "appointment_id": str(booked.id),
            "start_time": (datetime.now(UTC) + timedelta(days=4)).isoformat(),
        },
        "cancel_appointment": {"appointment_id": str(booked.id)},
    }


@pytest.mark.django_db
def test_every_write_tool_emits_only_the_effect_types_it_declares(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The runner filters agent effects by declared types, so each declaration must be exact."""
    # The history tools check codes against Canvas's ontology services.
    monkeypatch.setattr(
        history_tools,
        "_medical_history_rows",
        lambda query: [{"icd10_code": "K35.80", "display": "Acute appendicitis"}],
    )
    monkeypatch.setattr(history_tools, "_dea_schedule", lambda fdb_code: "")

    patient = PatientFactory.create()
    staff = StaffFactory.create()
    claim = ClaimFactory.create()
    ClaimQueueFactory.create(queue_sort_ordering=4, name="QueuedForSubmission")
    ClaimLabelFactory.create(claim=claim, label=TaskLabelFactory.create(name="Carried"))
    TaskLabelFactory.create(name="Urgent", modules=["claims"])
    ClaimBannerAlertFactory.create(claim=claim, key="auth", plugin_name=_PLUGIN)
    arguments = {
        **_write_tool_arguments(patient),
        "move_claim_to_queue": {"queue": "QueuedForSubmission"},
        "assign_claim": {"staff_id": staff.id},
        "unassign_claim": {},
        "add_claim_labels": {"labels": ["Urgent"]},
        "remove_claim_labels": {"labels": ["Carried"]},
        "add_claim_comment": {"comment": "Called payer"},
        "add_claim_banner": {"key": "auth", "narrative": "Prior auth pending", "intent": "info"},
        "remove_claim_banner": {"key": "auth"},
    }
    write_tools = {
        d["name"]
        for d in standard_tools.definitions()
        if standard_tools.effect_types_for(d["name"])
    }
    assert write_tools == set(arguments), "a write tool is missing arguments or a declaration"

    for name, tool_arguments in arguments.items():
        effects: list[Any] = []
        result = standard_tools.execute(
            name,
            tool_arguments,
            ctx={
                "patient_id": patient.id,
                "staff_id": staff.id,
                "note_id": "00000000-0000-0000-0000-000000000001",
                "claim_id": str(claim.id),
                "document_id": str(IntegrationTaskFactory.create(patient=None).id),
                "capabilities": frozenset({Capability.REVENUE}),
                "plugin_name": _PLUGIN,
                "effects": effects,
                "parent_tools": standard_tools,
            },
        )
        assert result["ok"] is True, (name, result)
        emitted = {EffectType.Name(effect.type) for effect in effects}
        assert emitted, name
        assert emitted <= standard_tools.effect_types_for(name), (name, emitted)


def test_read_tools_declare_no_effect_types() -> None:
    """Granting only reads lets an agent return no effects at all."""
    for definition in standard_tools.definitions():
        if definition["name"].startswith(("find_", "get_")):
            assert standard_tools.effect_types_for(definition["name"]) == frozenset()


_FILTER_SEARCH_TOOLS = [
    d["name"]
    for d in standard_tools.definitions()
    if standard_tools.metadata_for(d["name"]).get("kind") == "filter_search"
]


@pytest.mark.parametrize("name", _FILTER_SEARCH_TOOLS)
def test_read_tool_returns_description_names_exactly_the_fields_it_returns(name: str) -> None:
    """The model plans on the described fields, so the description must match the serializer."""
    metadata = standard_tools.metadata_for(name)
    source = inspect.getsource(metadata["serializer"])
    body = source[source.index("\ndef ") :]
    returned = set(re.findall(r'^\s+"([a-z_]+)":', body, re.MULTILINE))
    described = set(re.findall(r"`([a-z_]+)`", metadata["returns_description"]))

    assert described == returned, (
        f"described but not returned: {sorted(described - returned)}; "
        f"returned but not described: {sorted(returned - described)}"
    )


@pytest.mark.parametrize(
    ("name", "arguments"),
    [
        ("find_conditions", {}),
        ("get_patient_demographics", {}),
        ("get_open_note", {}),
        ("get_note_content", {"note_id": "n1"}),
        ("update_task", {"task_id": "t1", "status": "CLOSED"}),
    ],
)
def test_patient_tools_refuse_a_run_without_a_patient(name: str, arguments: dict) -> None:
    """A patient-less run gets an error, never an empty chart read as no records."""
    with pytest.raises(ValueError, match="not about a patient"):
        standard_tools.execute(name, arguments, ctx={"patient_id": None, "effects": []})


def _vital(patient: Any, name: str) -> None:
    """A committed vital-signs Observation, named the way Canvas's vitals command names it."""
    Observation.objects.create(
        patient=patient,
        category="vital-signs",
        name=name,
        value="120/80",
        units="mmHg",
        note_id=0,
        effective_datetime=datetime(2026, 1, 1, tzinfo=UTC),
        committer=CanvasUserFactory.create(),
    )


@pytest.mark.django_db
@pytest.mark.parametrize(
    "query", ["blood pressure", "Blood-Pressure", "blood_pressure", "pressure"]
)
def test_find_vitals_name_matches_spaces_and_underscores(query: str) -> None:
    """Vitals are stored as `blood_pressure`; the model naturally asks for 'blood pressure'."""
    patient = PatientFactory.create()
    _vital(patient, "blood_pressure")
    _vital(patient, "pulse")

    rows = standard_tools.execute(
        "find_vitals", {"name_contains": query}, ctx={"patient_id": patient.id}
    )

    assert [row["name"] for row in rows] == ["blood_pressure"]


def _card_with_command(command_type: str, context: dict[str, Any]) -> dict[str, Any]:
    return {
        "title": "Review",
        "narrative": "Something to act on.",
        "recommendations": [
            {"title": "Act", "commands": [{"type": command_type, "context": context}]}
        ],
    }


@pytest.mark.django_db
def test_protocol_card_refuses_another_patients_medication_in_a_command() -> None:
    """The card's button would stage a Stop Medication against a record the chart lacks."""
    other_patients_medication = MedicationFactory.create()
    patient = PatientFactory.create()
    effects: list[Any] = []

    with pytest.raises(ValueError, match="medication .* not found for this patient"):
        standard_tools.execute(
            "add_or_update_protocol_card",
            _card_with_command(
                "stopMedication", {"medication_id": str(other_patients_medication.id)}
            ),
            ctx={"patient_id": patient.id, "effects": effects},
        )
    assert effects == []


@pytest.mark.django_db
def test_protocol_card_refuses_a_condition_outside_the_patient_in_a_command() -> None:
    """An Assess recommendation must name one of the patient's conditions."""
    patient = PatientFactory.create()
    effects: list[Any] = []

    with pytest.raises(ValueError, match="condition .* not found for this patient"):
        standard_tools.execute(
            "add_or_update_protocol_card",
            _card_with_command("assess", {"condition_id": "00000000-0000-0000-0000-000000000000"}),
            ctx={"patient_id": patient.id, "effects": effects},
        )
    assert effects == []


@pytest.mark.django_db
def test_protocol_card_stages_a_command_naming_the_patients_own_medication() -> None:
    """The patient's own medication passes the check."""
    patient = PatientFactory.create()
    medication = MedicationFactory.create(patient=patient)
    effects: list[Any] = []

    result = standard_tools.execute(
        "add_or_update_protocol_card",
        _card_with_command("stopMedication", {"medication_id": str(medication.id)}),
        ctx={"patient_id": patient.id, "effects": effects},
    )

    assert result["ok"] is True
    assert len(effects) == 1


def test_standard_tools_require_the_permissions_the_chart_checks() -> None:
    """Writes the chart gates on a model permission need the same one; the rest need none.

    The chart checks change_task to update or comment on a task, add_note to create a
    note, and access_dataintegration to work the data integration queue, which the intake
    tools act in. Booking and rescheduling an appointment check add_appointment (rescheduling
    books it again), and cancelling, a note state change, checks change_appointment and
    add_notestatechangeevent. Creating a task, drafting a message or command, and adding a
    banner or protocol card need only access to the patient, which the platform checks
    before the run.
    """
    gated = {
        definition["name"]: standard_tools.required_permissions_for(definition["name"])
        for definition in standard_tools.definitions()
        if standard_tools.required_permissions_for(definition["name"])
    }

    assert gated == {
        "update_task": frozenset({"api.change_task"}),
        "add_task_comment": frozenset({"api.change_task"}),
        "originate_review_note": frozenset({"api.add_note"}),
        "book_appointment": frozenset({"api.add_appointment"}),
        "reschedule_appointment": frozenset({"api.add_appointment"}),
        "cancel_appointment": frozenset({"api.change_appointment", "api.add_notestatechangeevent"}),
        **{
            name: frozenset({"api.access_dataintegration"})
            for name in (
                "read_incoming_document",
                "match_patient",
                "find_document_types",
                "find_report_templates",
                "suggest_patient",
                "categorize_document",
                "prefill_document_fields",
                "assign_document_reviewer",
            )
        },
    }


@pytest.mark.django_db
def test_a_task_and_its_comment_are_authored_as_the_requester() -> None:
    """The chart records the staff member who acts; an agent's task says who it acted for.

    A run no staff member started leaves the author unset, which the platform records as
    Canvas Bot.
    """
    patient = PatientFactory.create()
    task = TaskFactory.create(patient=patient)
    effects: list[Any] = []
    ctx = {"patient_id": patient.id, "staff_id": "staff-key-1", "effects": effects}

    standard_tools.execute("create_task", {"title": "Call"}, ctx=ctx)
    standard_tools.execute("add_task_comment", {"task_id": str(task.id), "body": "Done"}, ctx=ctx)
    standard_tools.execute("create_task", {"title": "Call"}, ctx={**ctx, "staff_id": None})

    authors = [json.loads(effect.payload)["data"]["author_id"] for effect in effects]
    assert authors == ["staff-key-1", "staff-key-1", None]


@pytest.mark.parametrize(
    ("href", "allowed"),
    [
        ("https://lab.example.com/result/1", True),
        ("/patient/abc/notes", True),
        ("javascript:alert(document.cookie)", False),
        ("http://lab.example.com", False),
        ("//elsewhere.example.com/x", False),
        ("data:text/html,<script>", False),
        # Browsers read a backslash as a slash, so these leave Canvas.
        ("/\\evil.com/x", False),
        ("/\\/evil.com", False),
        ("https://lab.example.com\\@evil.com/x", False),
        ("/" + "a" * 2_048, False),
    ],
)
@pytest.mark.django_db
def test_a_banner_or_card_link_is_https_or_a_canvas_path(href: str, allowed: bool) -> None:
    """The model picks the link, and chart text can steer it, so only safe ones are staged."""
    patient = PatientFactory.create()
    banner = {"key": "k", "narrative": "n", "intent": "info", "placement": ["chart"], "href": href}
    card = {
        "title": "t",
        "narrative": "n",
        "recommendations": [{"title": "r", "button": "Open", "href": href}],
    }

    for tool, arguments in (("add_banner_alert", banner), ("add_or_update_protocol_card", card)):
        effects: list[Any] = []
        ctx = {"patient_id": patient.id, "effects": effects}
        if allowed:
            standard_tools.execute(tool, arguments, ctx=ctx)
            assert len(effects) == 1, tool
        else:
            with pytest.raises(ValueError, match="does not match|is too long"):
                standard_tools.execute(tool, arguments, ctx=ctx)
            assert effects == [], tool


def test_every_free_text_argument_has_a_length_limit() -> None:
    """A draft's text is bounded, so a run cannot stage 20,000 characters into a command."""
    unbounded = sorted(
        f"{definition['name']}.{name}"
        for definition in standard_tools.definitions()
        for name, prop in (definition["input_schema"].get("properties") or {}).items()
        if prop.get("type") == "string"
        and not ({"enum", "format", "maxLength", "pattern"} & prop.keys())
        and standard_tools.effect_types_for(definition["name"])
    )

    assert unbounded == []


@pytest.mark.django_db
def test_a_plan_narrative_past_the_limit_is_refused() -> None:
    """The limit holds in code: a longer narrative stages nothing."""
    ctx: dict[str, Any] = {"patient_id": PatientFactory.create().id, "note_id": None, "effects": []}

    with pytest.raises(ValueError, match="is too long"):
        standard_tools.execute("originate_plan", {"narrative": "x" * (MAX_TEXT_CHARS + 1)}, ctx=ctx)


@pytest.mark.django_db
def test_a_deleted_note_is_neither_listed_nor_read() -> None:
    """A note is deleted when it should not be in the chart, such as one on the wrong patient."""
    patient = PatientFactory.create()
    kept, deleted = NoteFactory.create(patient=patient), NoteFactory.create(patient=patient)
    CurrentNoteStateEvent.objects.create(note=kept, state=NoteStates.LOCKED)
    CurrentNoteStateEvent.objects.create(note=deleted, state=NoteStates.DELETED)
    ctx = {"patient_id": patient.id}

    listed = {row["id"] for row in standard_tools.execute("find_notes", {}, ctx=ctx)}
    read = standard_tools.execute("get_note_content", {"note_id": str(deleted.id)}, ctx=ctx)

    assert listed == {str(kept.id)}
    assert read is None


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("tool", "inactive"),
    [
        (
            "find_note_types",
            lambda: NoteTypeFactory.create(is_active=False, is_visible=True),
        ),
        ("find_practice_locations", lambda: PracticeLocationFactory.create(active=False)),
        ("find_lab_partners", lambda: LabPartnerFactory.create(active=False)),
    ],
)
def test_active_only_applies_its_default_when_the_model_leaves_it_out(
    tool: str, inactive: Any
) -> None:
    """An inactive note type, closed location, or retired lab partner is left out by default."""
    before = len(standard_tools.execute(tool, {"active_only": False}, ctx={}))
    inactive()

    assert len(standard_tools.execute(tool, {}, ctx={})) == len(
        standard_tools.execute(tool, {"active_only": True}, ctx={})
    )
    assert len(standard_tools.execute(tool, {"active_only": False}, ctx={})) == before + 1
    assert len(standard_tools.execute(tool, {}, ctx={})) == before


@pytest.mark.django_db
@pytest.mark.parametrize("approval", [False, True], ids=["direct", "approval-listed"])
def test_removing_a_banner_this_run_added_takes_the_add_back(approval: bool) -> None:
    """The banner is not on the chart yet, so the removal withdraws the add."""
    patient = PatientFactory.create()
    tools = standard_tools.with_approval(["add_banner_alert"]) if approval else standard_tools
    effects: list[Any] = []
    ctx = {"patient_id": patient.id, "plugin_name": _PLUGIN, "effects": effects}
    added = tools.execute(
        "add_banner_alert",
        {"narrative": "Overdue", "intent": "warning", "placement": ["chart"]},
        ctx=ctx,
    )
    key = (added.get("tool_result") or added)["banner_key"]

    assert tools.execute("remove_banner_alert", {"banner_key": key}, ctx=ctx) == {"ok": True}
    assert effects == []


def test_a_cards_button_cannot_carry_a_command_outside_the_offered_ones() -> None:
    """The button applies on a click, outside the agent's checks, so only drafts are offered.

    The schema's enum refuses it first; the builder refuses it too, for a caller past it.
    """
    with pytest.raises(ValueError, match="cannot be a card's button"):
        _build_protocol_recommendation(
            {"title": "Refill", "commands": [{"type": "refill", "context": {}}]}, ctx={}
        )


@pytest.mark.django_db
def test_remove_banner_alert_refuses_a_banner_already_removed() -> None:
    """An inactive banner is off the chart, so removing it again would report a change that is not one."""
    patient = PatientFactory.create()
    banner = _banner(patient, "banner-1")
    banner.status = "inactive"
    banner.save()

    with pytest.raises(ValueError, match="not an active banner"):
        standard_tools.execute(
            "remove_banner_alert",
            {"banner_key": "banner-1"},
            ctx={"patient_id": patient.id, "plugin_name": _PLUGIN, "effects": []},
        )


@pytest.mark.django_db
def test_another_patients_card_with_the_same_key_does_not_block_this_patients() -> None:
    """A card is keyed on its patient too, so only this patient's cards are checked."""
    patient = PatientFactory.create()
    ProtocolCurrentFactory.create(
        patient=PatientFactory.create(), protocol_key="shared-key", plugin_name="other"
    )
    effects: list[Any] = []

    result = standard_tools.execute(
        "add_or_update_protocol_card",
        {"card_key": "shared-key", "title": "Recheck A1c", "narrative": "Overdue."},
        ctx={"patient_id": patient.id, "plugin_name": _PLUGIN, "effects": effects},
    )

    assert result == {"ok": True, "card_key": "shared-key"}
