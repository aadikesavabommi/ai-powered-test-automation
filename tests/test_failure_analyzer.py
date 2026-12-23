from unittest.mock import Mock

import pytest

from ai.mock_failure_analyzer import MockFailureAnalyzer
from core.failure_analyzer import FailureAnalyzer
from models.test_result import TestResult as ResultModel


pytestmark = pytest.mark.regression


@pytest.fixture
def analyzer():
    return FailureAnalyzer(provider=MockFailureAnalyzer())


def make_result(
    reason=None,
    status="failed",
    expected=200,
    actual=200,
    test_id="TC001",
):
    return ResultModel(
        test_id=test_id,
        requirement_id="REQ001",
        title="API response validation",
        method="GET",
        endpoint="/posts/1",
        status=status,
        expected_status=expected,
        actual_status=actual,
        failure_reason=reason,
        response_time_ms=150,
    )


@pytest.mark.smoke
@pytest.mark.parametrize(
    "reason, status, expected, actual, failure_type, severity",
    [
        (
            "Request timed out",
            "error", 200, None,
            "timeout", "medium",
        ),
        (
            "Connection failed",
            "error", 200, None,
            "connection_error", "high",
        ),
        (
            "Unexpected redirect",
            "failed", 200, 302,
            "unexpected_redirect", "high",
        ),
        (
            "Expected HTTP 200, received HTTP 500",
            "failed", 200, 500,
            "status_code_mismatch", "high",
        ),
        (
            "Missing response field: title",
            "failed", 200, 200,
            "missing_response_field", "high",
        ),
        (
            "Expected a JSON object",
            "failed", 200, 200,
            "invalid_response_format", "high",
        ),
        (
            "Response mismatch for field id",
            "failed", 200, 200,
            "response_mismatch", "medium",
        ),
        (
            "Unrecognized execution failure",
            "failed", 200, 200,
            "unknown", "medium",
        ),
    ],
)
def test_failure_classification(
    analyzer,
    reason,
    status,
    expected,
    actual,
    failure_type,
    severity,
):
    result = make_result(reason, status, expected, actual)

    analysis = analyzer.analyze(result)

    assert analysis.test_id == result.test_id
    assert analysis.failure_type == failure_type
    assert analysis.severity == severity
    assert analysis.analysis_mode == "mock"
    assert analysis.possible_causes
    assert analysis.recommended_actions
    assert result.test_id in analysis.summary
    assert reason in analysis.summary


def test_missing_failure_reason(analyzer):
    result = make_result()

    analysis = analyzer.analyze(result)

    assert analysis.failure_type == "unknown"
    assert "No failure details available" in analysis.summary


def test_case_insensitive_classification(analyzer):
    result = make_result(
        reason="REQUEST TIMEOUT",
        status="error",
        actual=None,
    )

    analysis = analyzer.analyze(result)

    assert analysis.failure_type == "timeout"


def test_passed_result_rejected(analyzer):
    result = make_result(status="passed")

    with pytest.raises(ValueError, match="Passed tests"):
        analyzer.analyze(result)


def test_mock_provider_rejects_passed_result():
    provider = MockFailureAnalyzer()
    result = make_result(status="passed")

    with pytest.raises(ValueError, match="Passed tests"):
        provider.analyze(result)


@pytest.mark.smoke
def test_batch_failure_analysis(analyzer):
    results = [
        make_result(status="passed", test_id="TC001"),
        make_result(
            reason="Unexpected status",
            actual=500,
            test_id="TC002",
        ),
        make_result(
            reason="Request timed out",
            status="error",
            actual=None,
            test_id="TC003",
        ),
    ]

    analyses = analyzer.analyze_results(results)

    assert len(analyses) == 2
    assert [a.test_id for a in analyses] == ["TC002", "TC003"]
    assert analyses[0].failure_type == "status_code_mismatch"
    assert analyses[1].failure_type == "timeout"


def test_empty_batch(analyzer):
    assert analyzer.analyze_results([]) == []


def test_all_passed_batch(analyzer):
    results = [
        make_result(status="passed", test_id="TC001"),
        make_result(status="passed", test_id="TC002"),
    ]

    assert analyzer.analyze_results(results) == []


def test_mismatched_analysis_test_id():
    result = make_result(reason="Response mismatch")

    analysis = MockFailureAnalyzer().analyze(result)
    analysis.test_id = "TC999"

    provider = Mock()
    provider.analyze.return_value = analysis

    analyzer = FailureAnalyzer(provider=provider)

    with pytest.raises(ValueError, match="test ID does not match"):
        analyzer.analyze(result)


def test_analysis_provider_failure():
    provider = Mock()
    provider.analyze.side_effect = RuntimeError(
        "Analysis provider unavailable"
    )

    analyzer = FailureAnalyzer(provider=provider)
    result = make_result(reason="Response mismatch")

    with pytest.raises(
        RuntimeError, match="Analysis provider unavailable"
    ):
        analyzer.analyze(result)