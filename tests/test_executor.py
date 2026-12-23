from unittest.mock import Mock, patch

import pytest
import requests

from core.test_executor import TestExecutor as Executor


pytestmark = pytest.mark.regression


@pytest.fixture
def executor():
    return Executor()


@pytest.fixture
def mock_get():
    with patch("core.test_executor.requests.get") as mocked:
        yield mocked


def make_response(status_code, payload):
    response = Mock()
    response.status_code = status_code
    response.json.return_value = payload
    return response


@pytest.mark.smoke
def test_successful_api_execution(
    executor, sample_test_case, mock_get
):
    mock_get.return_value = make_response(
        200, sample_test_case.expected_response
    )

    result = executor.execute(sample_test_case)

    assert result.status == "passed"
    assert result.actual_status == 200
    assert result.failure_reason is None
    assert result.response_time_ms >= 0

    mock_get.assert_called_once_with(
        "https://jsonplaceholder.typicode.com/posts/1",
        timeout=executor.timeout,
        allow_redirects=False,
    )


def test_expected_not_found(executor, sample_suite, mock_get):
    case = sample_suite.test_cases[1]

    mock_get.return_value = make_response(404, {})

    result = executor.execute(case)

    assert result.status == "passed"
    assert result.actual_status == 404


def test_status_code_mismatch(
    executor, sample_test_case, mock_get
):
    mock_get.return_value = make_response(
        500, {"error": "Internal server error"}
    )

    result = executor.execute(sample_test_case)

    assert result.status == "failed"
    assert result.actual_status == 500
    assert result.failure_reason


def test_response_field_mismatch(
    executor, sample_test_case, mock_get
):
    payload = dict(sample_test_case.expected_response)
    payload["id"] = 999

    mock_get.return_value = make_response(200, payload)

    result = executor.execute(sample_test_case)

    assert result.status == "failed"
    assert result.failure_reason


def test_missing_response_field(
    executor, sample_test_case, mock_get
):
    payload = dict(sample_test_case.expected_response)
    del payload["title"]

    mock_get.return_value = make_response(200, payload)

    result = executor.execute(sample_test_case)

    assert result.status == "failed"
    assert result.failure_reason


def test_non_json_response(
    executor, sample_test_case, mock_get
):
    response = Mock()
    response.status_code = 200
    response.json.side_effect = ValueError("Invalid JSON")
    response.text = "Unexpected HTML response"

    mock_get.return_value = response

    result = executor.execute(sample_test_case)

    assert result.status == "failed"
    assert result.actual_response == "Unexpected HTML response"


@pytest.mark.parametrize(
    "exception",
    [
        requests.exceptions.Timeout("Request timed out"),
        requests.exceptions.ConnectionError("Connection failed"),
        requests.exceptions.RequestException("Request failed"),
    ],
)
def test_network_failure(
    executor, sample_test_case, mock_get, exception
):
    mock_get.side_effect = exception

    result = executor.execute(sample_test_case)

    assert result.status == "error"
    assert result.actual_status is None
    assert result.failure_reason
    assert result.response_time_ms >= 0


def test_redirect_rejected(
    executor, sample_test_case, mock_get
):
    sample_test_case.expected_status = 302
    sample_test_case.expected_response = None

    mock_get.return_value = make_response(302, {})

    result = executor.execute(sample_test_case)

    assert result.status == "failed"


@pytest.mark.parametrize(
    "method", ["POST", "PUT", "PATCH", "DELETE"]
)
def test_unsupported_method(
    executor, sample_test_case, mock_get, method
):
    sample_test_case.method = method

    with pytest.raises(ValueError):
        executor.execute(sample_test_case)

    mock_get.assert_not_called()


@pytest.mark.smoke
@pytest.mark.parametrize(
    "endpoint",
    [
        "https://example.com/posts/1",
        "//example.com/posts/1",
        "/users/1",
        "/posts/../users/1",
        "/posts/1?admin=true",
    ],
)
def test_unsafe_endpoint(
    executor, sample_test_case, mock_get, endpoint
):
    sample_test_case.endpoint = endpoint

    with pytest.raises(ValueError):
        executor.execute(sample_test_case)

    mock_get.assert_not_called()


def test_get_request_with_body(
    executor, sample_test_case, mock_get
):
    sample_test_case.request_body = {"title": "Invalid body"}

    with pytest.raises(ValueError):
        executor.execute(sample_test_case)

    mock_get.assert_not_called()