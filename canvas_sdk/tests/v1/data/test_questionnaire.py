import pytest
from django.db import models
from django.db.models import Q

from canvas_sdk.test_utils.factories import QuestionnaireFactory
from canvas_sdk.v1.data.questionnaire import (
    InterviewQuerySet,
    InterviewQuestionResponse,
    Questionnaire,
    QuestionnaireSource,
)
from canvas_sdk.value_set.value_set import ValueSet


class _LoincSampleValueSet(ValueSet):
    """Tiny value set fixture for the find() lookup tests."""

    VALUE_SET_NAME = "Loinc Sample"
    OID = "tests.loinc-sample"
    LOINC = {"68536-0", "72166-2"}


def test_interview_queryset_find_q_object_targets_questionnaire_codes() -> None:
    """Interview.find() routes through the related Questionnaire's code_system+code."""
    expected = Q(
        questionnaires__code_system="LOINC",
        questionnaires__code__in=["68536-0", "72166-2"],
    )
    actual = InterviewQuerySet.q_object("LOINC", ["68536-0", "72166-2"])
    assert actual == expected


def test_interview_queryset_codings_uses_value_set_name_not_url() -> None:
    """Lookup uses the code system *name* (LOINC) per ValueSetLookupByNameQuerySetMixin."""
    codings = dict(InterviewQuerySet.codings(_LoincSampleValueSet))
    assert codings == {"LOINC": {"68536-0", "72166-2"}}


def test_interview_question_response_exposes_the_date_answer() -> None:
    """A date answer is available as a real date, and is null for other question types."""
    field = InterviewQuestionResponse._meta.get_field("response_option_date")
    assert isinstance(field, models.DateField)
    assert field.null


def test_questionnaire_exposes_the_creating_plugin() -> None:
    """The plugin that created a questionnaire is exposed by name, blank when none did."""
    field = Questionnaire._meta.get_field("plugin_name")
    assert isinstance(field, models.CharField)
    assert field.max_length == 256
    assert not field.null


def test_questionnaire_exposes_how_it_was_created() -> None:
    """How a questionnaire was created is exposed as a source choice."""
    field = Questionnaire._meta.get_field("source")
    assert isinstance(field, models.CharField)
    assert field.max_length == 32
    assert not field.null
    assert field.choices == QuestionnaireSource.choices


@pytest.mark.django_db
def test_excluding_plugins_keeps_questionnaires_no_plugin_created() -> None:
    """Excluding plugin names keeps questionnaires with a blank plugin_name."""
    QuestionnaireFactory.create(name="From example_plugin", plugin_name="example_plugin")
    QuestionnaireFactory.create(name="From other_plugin", plugin_name="other_plugin")
    QuestionnaireFactory.create(name="From no plugin", plugin_name="")

    names = set(
        Questionnaire.objects.exclude(plugin_name__in=["example_plugin"]).values_list(
            "name", flat=True
        )
    )

    assert names == {"From other_plugin", "From no plugin"}
