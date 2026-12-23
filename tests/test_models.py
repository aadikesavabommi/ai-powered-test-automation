import pytest
from pydantic import ValidationError

from models.test_case import TestCase as CaseModel
from models.test_case import TestSuite as SuiteModel


pytestmark = pytest.mark.regression


@pytest.mark.smoke
def test_valid_test_case(sample_test_case):
    assert sample_test_case.test_id == "TC001"
    assert sample_test_case.method == "GET"
    assert sample_test_case.expected_status == 200
    assert sample_test_case.endpoint == "/posts/1"


@pytest.mark.parametrize(
    "field, value",
    [
        ("test_id", ""),
        ("requirement_id", ""),
        ("title", "API"),
        ("description", "Short"),
        ("category", "unknown"),
        ("priority", "urgent"),
        ("method", "INVALID"),
        ("endpoint", "posts/1"),
        ("expected_status", 99),
        ("expected_status", 600),
        ("request_body", "invalid"),
        ("expected_response", ["invalid"]),
    ],
)
def test_invalid_test_case(sample_test_case, field, value):
    data = sample_test_case.model_dump()
    data[field] = value

    with pytest.raises(ValidationError):
        CaseModel.model_validate(data)


@pytest.mark.parametrize("status_code", [100, 200, 404, 599])
def test_valid_status_codes(sample_test_case, status_code):
    data = sample_test_case.model_dump()
    data["expected_status"] = status_code

    case = CaseModel.model_validate(data)

    assert case.expected_status == status_code


def test_unexpected_test_case_field(sample_test_case):
    data = sample_test_case.model_dump()
    data["unknown_field"] = True

    with pytest.raises(ValidationError):
        CaseModel.model_validate(data)


@pytest.mark.smoke
def test_valid_test_suite(sample_suite):
    assert sample_suite.requirement == "Retrieve a post by ID"
    assert len(sample_suite.test_cases) == 5


def test_empty_test_suite(sample_suite):
    data = sample_suite.model_dump()
    data["test_cases"] = []

    with pytest.raises(ValidationError):
        SuiteModel.model_validate(data)


def test_invalid_nested_test_case(sample_suite):
    data = sample_suite.model_dump()
    data["test_cases"][0]["method"] = "INVALID"

    with pytest.raises(ValidationError):
        SuiteModel.model_validate(data)


def test_suite_json_roundtrip(sample_suite):
    restored = SuiteModel.model_validate_json(
        sample_suite.model_dump_json()
    )

    assert restored == sample_suite