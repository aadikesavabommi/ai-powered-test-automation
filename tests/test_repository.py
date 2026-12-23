import sqlite3

import pytest

from models.test_result import TestResult as ResultModel


pytestmark = pytest.mark.regression


@pytest.fixture
def sample_results():
    return [
        ResultModel(
            test_id="TC001",
            requirement_id="REQ001",
            title="Retrieve existing post",
            method="GET",
            endpoint="/posts/1",
            status="passed",
            expected_status=200,
            actual_status=200,
            response_time_ms=100,
        ),
        ResultModel(
            test_id="TC002",
            requirement_id="REQ001",
            title="Validate unexpected response",
            method="GET",
            endpoint="/posts/2",
            status="failed",
            expected_status=404,
            actual_status=200,
            response_time_ms=200,
            failure_reason="Unexpected HTTP status",
        ),
        ResultModel(
            test_id="TC003",
            requirement_id="REQ001",
            title="Validate request timeout",
            method="GET",
            endpoint="/posts/3",
            status="error",
            expected_status=200,
            response_time_ms=300,
            failure_reason="Request timed out",
        ),
    ]


def test_empty_execution_history(test_repository):
    assert test_repository.get_runs() == []


@pytest.mark.smoke
def test_save_execution_run(
    test_repository, sample_requirement, sample_results
):
    run_id = test_repository.save_run(
        sample_requirement, sample_results, "mock"
    )

    run = test_repository.get_run(run_id)

    assert run is not None
    assert run["requirement_id"] == "REQ001"
    assert run["total_tests"] == 3
    assert run["passed"] == 1
    assert run["failed"] == 1
    assert run["errors"] == 1
    assert run["pass_rate"] == 33.33
    assert run["average_response_time_ms"] == 200
    assert run["ai_mode"] == "mock"


@pytest.mark.smoke
def test_result_persistence(
    test_repository, sample_requirement, sample_results
):
    run_id = test_repository.save_run(
        sample_requirement, sample_results, "mock"
    )

    restored = test_repository.get_results(run_id)

    assert restored == sample_results


def test_multiple_execution_runs(
    test_repository, sample_requirement, sample_results
):
    first_run = test_repository.save_run(
        sample_requirement, sample_results, "mock"
    )

    second_run = test_repository.save_run(
        sample_requirement, sample_results, "mock"
    )

    runs = test_repository.get_runs()

    assert first_run != second_run
    assert len(runs) == 2
    assert {run["run_id"] for run in runs} == {
        first_run, second_run
    }


def test_unknown_run(test_repository):
    assert test_repository.get_run("unknown-run") is None


def test_unknown_run_results(test_repository):
    assert test_repository.get_results("unknown-run") == []


def test_empty_results_rejected(
    test_repository, sample_requirement
):
    with pytest.raises(ValueError):
        test_repository.save_run(
            sample_requirement, [], "mock"
        )

    assert test_repository.get_runs() == []


def test_requirement_mismatch_rejected(
    test_repository, sample_requirement, sample_results
):
    sample_results[0].requirement_id = "REQ999"

    with pytest.raises(ValueError):
        test_repository.save_run(
            sample_requirement, sample_results, "mock"
        )

    assert test_repository.get_runs() == []


def test_invalid_ai_mode(
    test_repository, sample_requirement, sample_results
):
    with pytest.raises(ValueError):
        test_repository.save_run(
            sample_requirement, sample_results, "invalid"
        )

    assert test_repository.get_runs() == []


def test_duplicate_result_transaction_rollback(
    test_repository, sample_requirement, sample_results
):
    sample_results[1].test_id = sample_results[0].test_id

    with pytest.raises(sqlite3.IntegrityError):
        test_repository.save_run(
            sample_requirement, sample_results, "mock"
        )

    assert test_repository.get_runs() == []