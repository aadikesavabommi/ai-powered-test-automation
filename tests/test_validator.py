import pytest

from core.test_validator import TestSuiteValidator as SuiteValidator


pytestmark = pytest.mark.regression


@pytest.fixture
def validator():
    return SuiteValidator()


@pytest.mark.smoke
def test_valid_suite(validator, sample_suite, sample_requirement):
    errors = validator.validate(sample_suite, sample_requirement)

    assert errors == []


def test_requirement_title_mismatch(
    validator, sample_suite, sample_requirement
):
    sample_suite.requirement = "Different requirement"

    errors = validator.validate(sample_suite, sample_requirement)

    assert errors


def test_requirement_id_mismatch(
    validator, sample_suite, sample_requirement
):
    sample_suite.test_cases[0].requirement_id = "REQ999"

    errors = validator.validate(sample_suite, sample_requirement)

    assert errors


def test_duplicate_test_id(
    validator, sample_suite, sample_requirement
):
    sample_suite.test_cases[1].test_id = (
        sample_suite.test_cases[0].test_id
    )

    errors = validator.validate(sample_suite, sample_requirement)

    assert errors


def test_duplicate_test_scenario(
    validator, sample_suite, sample_requirement
):
    duplicate = sample_suite.test_cases[0].model_copy(deep=True)
    duplicate.test_id = "TC999"

    sample_suite.test_cases.append(duplicate)

    errors = validator.validate(sample_suite, sample_requirement)

    assert errors


@pytest.mark.parametrize(
    "method", ["POST", "PUT", "PATCH", "DELETE"]
)
def test_unsupported_http_method(
    validator, sample_suite, sample_requirement, method
):
    sample_suite.test_cases[0].method = method

    errors = validator.validate(sample_suite, sample_requirement)

    assert errors


@pytest.mark.smoke
@pytest.mark.parametrize(
    "endpoint",
    [
        "https://example.com/posts/1",
        "//example.com/posts/1",
        "/users/1",
        "/posts",
        "/posts/abc",
        "/posts/-1",
        "/posts/1?admin=true",
        "/posts/../users/1",
        "/posts/1234567",
    ],
)
def test_unsafe_endpoint(
    validator, sample_suite, sample_requirement, endpoint
):
    sample_suite.test_cases[0].endpoint = endpoint

    errors = validator.validate(sample_suite, sample_requirement)

    assert errors


def test_get_request_with_body(
    validator, sample_suite, sample_requirement
):
    sample_suite.test_cases[0].request_body = {
        "title": "Unexpected request body"
    }

    errors = validator.validate(sample_suite, sample_requirement)

    assert errors


def test_suite_size_limit(
    validator, sample_suite, sample_requirement
):
    template = sample_suite.test_cases[0]

    sample_suite.test_cases = [
        template.model_copy(
            deep=True,
            update={
                "test_id": f"TC{i:03d}",
                "endpoint": f"/posts/{i}",
                "expected_response": {"id": i},
            },
        )
        for i in range(1, 52)
    ]

    errors = validator.validate(sample_suite, sample_requirement)

    assert errors


def test_multiple_validation_errors(
    validator, sample_suite, sample_requirement
):
    sample_suite.test_cases[0].method = "DELETE"
    sample_suite.test_cases[0].endpoint = "/users/1"
    sample_suite.test_cases[0].requirement_id = "REQ999"

    errors = validator.validate(sample_suite, sample_requirement)

    assert len(errors) >= 3