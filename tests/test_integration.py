from unittest.mock import Mock, patch

import pytest

from ai.mock_provider import MockAIProvider
from ai.mock_failure_analyzer import MockFailureAnalyzer
from core.test_generator import TestGenerator as Generator
from core.test_executor import TestExecutor as Executor
from core.failure_analyzer import FailureAnalyzer
from core.metrics import calculate_metrics


pytestmark = pytest.mark.regression


def make_response(status, payload):
    response = Mock()
    response.status_code = status
    response.json.return_value = payload
    return response


@pytest.mark.smoke
def test_successful_end_to_end_workflow(
    sample_requirement, test_repository
):
    generator = Generator(provider=MockAIProvider())
    suite = generator.generate(sample_requirement)

    executor = Executor()

    responses = [
        make_response(200, suite.test_cases[0].expected_response),
        make_response(404, {}),
        make_response(404, {}),
        make_response(200, {"id": 100}),
        make_response(404, {}),
    ]

    with patch(
        "core.test_executor.requests.get",
        side_effect=responses,
    ) as mock_get:
        results = [
            executor.execute(case)
            for case in suite.test_cases
        ]

    metrics = calculate_metrics(results)

    assert mock_get.call_count == 5
    assert metrics["total_tests"] == 5
    assert metrics["passed"] == 5
    assert metrics["pass_rate"] == 100

    run_id = test_repository.save_run(
        sample_requirement, results, "mock"
    )

    assert test_repository.get_results(run_id) == results
    assert test_repository.get_run(run_id)["pass_rate"] == 100


@pytest.mark.smoke
def test_failure_analysis_workflow(
    sample_requirement, test_repository
):
    generator = Generator(provider=MockAIProvider())
    suite = generator.generate(sample_requirement)

    executor = Executor()

    with patch(
        "core.test_executor.requests.get",
        return_value=make_response(500, {}),
    ):
        result = executor.execute(suite.test_cases[0])

    assert result.status == "failed"

    analyzer = FailureAnalyzer(
        provider=MockFailureAnalyzer()
    )

    analyses = analyzer.analyze_results([result])

    assert len(analyses) == 1
    assert analyses[0].failure_type == "status_code_mismatch"
    assert analyses[0].severity == "high"
    assert analyses[0].test_id == result.test_id

    run_id = test_repository.save_run(
        sample_requirement, [result], "mock"
    )

    restored = test_repository.get_results(run_id)

    assert restored == [result]
    assert test_repository.get_run(run_id)["failed"] == 1
    assert test_repository.get_run(run_id)["pass_rate"] == 0