import pytest

from src.validation import validate_prediction_input


@pytest.fixture
def valid_payload():
    return {
        "age": 30,
        "sex": "female",
        "bmi": 25.5,
        "children": 1,
        "smoker": "no",
        "region": "northwest",
    }


def test_accepts_valid_dataset_values(valid_payload):
    features, errors = validate_prediction_input(valid_payload)

    assert errors == {}
    assert features == valid_payload


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("age", 17),
        ("age", 65),
        ("age", 30.5),
        ("bmi", 0),
        ("bmi", float("inf")),
        ("children", -1),
        ("children", 1.5),
        ("sex", "other"),
        ("smoker", "sometimes"),
        ("region", "central"),
    ],
)
def test_rejects_invalid_values(valid_payload, field, value):
    valid_payload[field] = value

    features, errors = validate_prediction_input(valid_payload)

    assert features is None
    assert field in errors


def test_reports_missing_and_unexpected_fields(valid_payload):
    del valid_payload["age"]
    valid_payload["unexpected"] = True

    features, errors = validate_prediction_input(valid_payload)

    assert features is None
    assert "age" in errors
    assert "unexpected" in errors


def test_rejects_non_object_body():
    features, errors = validate_prediction_input([])

    assert features is None
    assert "body" in errors
