import pytest

from core.metrics import calculate_metrics
from models.test_result import TestResult as ResultModel


pytestmark = pytest.mark.regression


def make_result(status, response_time, test_id="TC001"):
    return ResultModel(
        test_id=test_id,
        requirement_id="REQ001",
        title="API response validation",
        method="GET",
        endpoint="/posts/1",
        status=status,
        expected_status=200,
        actual_status=None if status == "error" else (
            200 if status == "passed" else 500
        ),
        response_time_ms=response_time,
    )


@pytest.mark.smoke
def test_empty_results():
    metrics = calculate_metrics([])

    assert metrics["total_tests"] == 0
    assert metrics["passed"] == 0
    assert metrics["failed"] == 0
    assert metrics["errors"] == 0
    assert metrics["pass_rate"] == 0
    assert metrics["failure_rate"] == 0
    assert metrics["error_rate"] == 0
    assert metrics["average_response_time_ms"] == 0
    assert metrics["total_duration_ms"] == 0


@pytest.mark.parametrize(
    "status, metric, rate",
    [
        ("passed", "passed", "pass_rate"),
        ("failed", "failed", "failure_rate"),
        ("error", "errors", "error_rate"),
    ],
)
def test_uniform_results(status, metric, rate):
    results = [
        make_result(status, 100, "TC001"),
        make_result(status, 200, "TC002"),
    ]

    metrics = calculate_metrics(results)

    assert metrics["total_tests"] == 2
    assert metrics[metric] == 2
    assert metrics[rate] == 100


@pytest.mark.smoke
def test_mixed_execution_results():
    results = [
        make_result("passed", 100, "TC001"),
        make_result("passed", 200, "TC002"),
        make_result("failed", 300, "TC003"),
        make_result("error", 400, "TC004"),
    ]

    metrics = calculate_metrics(results)

    assert metrics["total_tests"] == 4
    assert metrics["passed"] == 2
    assert metrics["failed"] == 1
    assert metrics["errors"] == 1
    assert metrics["pass_rate"] == 50
    assert metrics["failure_rate"] == 25
    assert metrics["error_rate"] == 25


def test_response_time_calculations():
    results = [
        make_result("passed", 100, "TC001"),
        make_result("passed", 200, "TC002"),
        make_result("failed", 300, "TC003"),
    ]

    metrics = calculate_metrics(results)

    assert metrics["average_response_time_ms"] == 200
    assert metrics["minimum_response_time_ms"] == 100
    assert metrics["maximum_response_time_ms"] == 300
    assert metrics["total_duration_ms"] == 600


def test_percentage_rounding():
    results = [
        make_result("passed", 100, "TC001"),
        make_result("failed", 100, "TC002"),
        make_result("error", 100, "TC003"),
    ]

    metrics = calculate_metrics(results)

    assert metrics["pass_rate"] == 33.33
    assert metrics["failure_rate"] == 33.33
    assert metrics["error_rate"] == 33.33


def test_response_time_rounding():
    results = [
        make_result("passed", 100.12, "TC001"),
        make_result("passed", 200.23, "TC002"),
        make_result("passed", 300.34, "TC003"),
    ]

    metrics = calculate_metrics(results)

    assert metrics["average_response_time_ms"] == 200.23
    assert metrics["total_duration_ms"] == 600.69


def test_single_execution():
    metrics = calculate_metrics([
        make_result("passed", 125.50)
    ])

    assert metrics["total_tests"] == 1
    assert metrics["pass_rate"] == 100
    assert metrics["average_response_time_ms"] == 125.50
    assert metrics["minimum_response_time_ms"] == 125.50
    assert metrics["maximum_response_time_ms"] == 125.50
    assert metrics["total_duration_ms"] == 125.50