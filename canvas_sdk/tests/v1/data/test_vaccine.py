import pytest
from django.core.exceptions import ValidationError

from canvas_sdk.test_utils.factories import VaccineFactory

NDC_FIELDS = {"ndc_dosage", "ndc_measure"}


def _clean_ndc_fields(**values: str) -> None:
    """Run the model's rules on a factory vaccine's NDC dosage and measure."""
    vaccine = VaccineFactory.build(**values)
    vaccine.clean_fields(exclude={f.name for f in vaccine._meta.fields} - NDC_FIELDS)


@pytest.mark.parametrize(
    "values",
    [{}, {"ndc_dosage": "2", "ndc_measure": "UN"}, {"ndc_dosage": "", "ndc_measure": ""}],
)
def test_vaccine_accepts_the_ndc_values_canvas_does(values: dict[str, str]) -> None:
    """The factory's own values, other valid ones, and blank ones all pass."""
    _clean_ndc_fields(**values)


@pytest.mark.parametrize(
    ("field", "value"),
    [("ndc_dosage", "0"), ("ndc_dosage", "0.5 mL"), ("ndc_measure", "mL")],
)
def test_vaccine_refuses_the_ndc_values_canvas_does(field: str, value: str) -> None:
    """Values Canvas would not save on a vaccine fail the model's rules."""
    with pytest.raises(ValidationError) as error:
        _clean_ndc_fields(**{field: value})
    assert set(error.value.message_dict) == {field}
