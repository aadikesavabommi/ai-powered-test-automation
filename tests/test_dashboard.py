import pytest

from streamlit.testing.v1 import AppTest

import config.settings as settings
import dashboard.overview as overview
import dashboard.execution_history as history
import dashboard.failure_analysis as failure_analysis
import dashboard.execute_tests as execute_tests

from models.test_result import TestResult as ResultModel


pytestmark = pytest.mark.regression


@pytest.fixture
def dashboard_app(monkeypatch, test_repository):
    monkeypatch.setattr(settings, "AI_MODE", "mock")

    for module in [
        overview,
        history,
        failure_analysis,
        execute_tests,
    ]:
        monkeypatch.setattr(
            module,
            "TestRepository",
            lambda: test_repository,
        )

    return AppTest.from_file(
        str(settings.BASE_DIR / "app.py"),
        default_timeout=30,
    )


@pytest.fixture
def stored_run(test_repository, sample_requirement):
    results = [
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
    ]

    return test_repository.save_run(
        sample_requirement, results, "mock"
    )


@pytest.mark.smoke
def test_application_startup(dashboard_app):
    app = dashboard_app.run()

    assert not app.exception
    assert app.title[0].value == (
        "AI-Powered Test Automation Platform"
    )
    assert app.sidebar.radio[0].value == "Dashboard"


def test_dashboard_empty_state(dashboard_app):
    app = dashboard_app.run()

    assert not app.exception

    assert any(
        "No test executions available" in item.value
        for item in app.info
    )


@pytest.mark.parametrize(
    "page",
    [
        "Dashboard",
        "Generate Tests",
        "Execute Tests",
        "Failure Analysis",
        "Execution History",
    ],
)
def test_page_navigation(dashboard_app, page):
    app = dashboard_app.run()

    app.sidebar.radio[0].set_value(page).run()

    assert not app.exception
    assert app.sidebar.radio[0].value == page


@pytest.mark.smoke
def test_dashboard_execution_metrics(
    dashboard_app, stored_run
):
    app = dashboard_app.run()

    assert not app.exception

    metrics = {
        metric.label: metric.value
        for metric in app.metric
    }

    assert metrics["Total Runs"] == "1"
    assert metrics["Total Tests"] == "2"
    assert metrics["Passed"] == "1"
    assert metrics["Failed"] == "1"
    assert metrics["Errors"] == "0"
    assert metrics["Pass Rate"] == "50.00%"
    assert metrics["Avg Response Time"] == "150.00 ms"


def test_execution_history_empty_state(dashboard_app):
    app = dashboard_app.run()

    app.sidebar.radio[0].set_value(
        "Execution History"
    ).run()

    assert not app.exception

    assert any(
        "No historical test runs available" in item.value
        for item in app.info
    )


@pytest.mark.smoke
def test_execution_history_stored_results(
    dashboard_app, stored_run
):
    app = dashboard_app.run()

    app.sidebar.radio[0].set_value(
        "Execution History"
    ).run()

    assert not app.exception
    assert app.selectbox[0].value == stored_run

    metrics = {
        metric.label: metric.value
        for metric in app.metric
    }

    assert metrics["Total Historical Runs"] == "1"
    assert metrics["Total Tests"] == "2"
    assert metrics["Passed"] == "1"
    assert metrics["Failed"] == "1"
    assert metrics["Pass Rate"] == "50.00%"

    assert len(app.dataframe) == 2
    assert len(app.dataframe[1].value) == 2

def open_generation_page(dashboard_app):
    app = dashboard_app.run()

    app.sidebar.radio[0].set_value(
        "Generate Tests"
    ).run()

    assert not app.exception

    return app


@pytest.mark.smoke
def test_generate_sample_requirement(dashboard_app):
    app = open_generation_page(dashboard_app)

    app.button[0].click().run()

    assert not app.exception

    assert any(
        "Successfully generated 5 validated test cases"
        in item.value
        for item in app.success
    )

    metrics = {
        metric.label: metric.value
        for metric in app.metric
    }

    assert metrics["Total Tests"] == "5"
    assert metrics["Positive"] == "1"
    assert metrics["Negative"] == "1"
    assert metrics["Boundary"] == "3"

    assert len(app.dataframe[0].value) == 5

    suite = app.session_state["generated_suite"]

    assert len(suite.test_cases) == 5

    assert all(
        case.requirement_id == "REQ001"
        for case in suite.test_cases
    )


@pytest.mark.parametrize(
    "field,index",
    [
        ("text_input", 0),
        ("text_input", 1),
        ("text_area", 0),
        ("text_area", 1),
    ],
)
def test_generate_rejects_empty_required_fields(
    dashboard_app, field, index
):
    app = open_generation_page(dashboard_app)

    getattr(app, field)[index].set_value("")

    app.button[0].click().run()

    assert not app.exception

    assert any(
        "Test generation failed" in item.value
        for item in app.error
    )

    assert "generated_suite" not in app.session_state


def test_mock_generation_rejects_custom_requirement(
    dashboard_app
):
    app = open_generation_page(dashboard_app)

    app.text_input[0].set_value("REQ999")

    app.button[0].click().run()

    assert not app.exception

    assert any(
        "Test generation failed" in item.value
        for item in app.error
    )

    assert "generated_suite" not in app.session_state


def test_generation_clears_previous_execution(
    dashboard_app
):
    app = open_generation_page(dashboard_app)

    app.button[0].click().run()

    assert not app.exception

    app.session_state["execution_results"] = []
    app.session_state["current_run_id"] = "previous-run"
    app.session_state["failure_analyses"] = []
    app.session_state["approved_suite"] = True

    app.button[0].click().run()

    assert not app.exception

    for key in [
        "execution_results",
        "current_run_id",
        "failure_analyses",
        "approved_suite",
    ]:
        assert key not in app.session_state

    assert len(
        app.session_state["generated_suite"].test_cases
    ) == 5


def open_execution_page(dashboard_app):
    app = open_generation_page(dashboard_app)

    app.button[0].click().run()

    assert not app.exception

    app.sidebar.radio[0].set_value(
        "Execute Tests"
    ).run()

    assert not app.exception

    return app


@pytest.fixture
def mocked_api(monkeypatch):
    from unittest.mock import Mock

    mock_get = Mock()

    monkeypatch.setattr(
        "core.test_executor.requests.get",
        mock_get,
    )

    return mock_get


def configure_api_responses(app, mocked_api):
    from unittest.mock import Mock

    suite = app.session_state["generated_suite"]
    responses = []

    for case in suite.test_cases:
        response = Mock()
        response.status_code = case.expected_status
        response.json.return_value = (
            case.expected_response or {}
        )
        responses.append(response)

    mocked_api.side_effect = responses


def test_execution_requires_generated_suite(
    dashboard_app
):
    app = dashboard_app.run()

    app.sidebar.radio[0].set_value(
        "Execute Tests"
    ).run()

    assert not app.exception

    assert any(
        "Generate a test suite before executing tests"
        in item.value
        for item in app.warning
    )


@pytest.mark.smoke
def test_execution_requires_approval(
    dashboard_app, mocked_api
):
    app = open_execution_page(dashboard_app)

    app.button[0].click().run()

    assert not app.exception

    assert any(
        "Approve the test suite before execution"
        in item.value
        for item in app.warning
    )

    mocked_api.assert_not_called()


@pytest.mark.smoke
def test_approved_execution_saves_results(
    dashboard_app, mocked_api, test_repository
):
    app = open_execution_page(dashboard_app)

    configure_api_responses(app, mocked_api)

    app.checkbox[0].set_value(True)
    app.button[0].click().run()

    assert not app.exception

    metrics = {
        metric.label: metric.value
        for metric in app.metric
    }

    assert metrics["Total Tests"] == "5"
    assert metrics["Passed"] == "5"
    assert metrics["Failed"] == "0"
    assert metrics["Errors"] == "0"
    assert metrics["Pass Rate"] == "100.00%"

    assert mocked_api.call_count == 5

    runs = test_repository.get_runs()

    assert len(runs) == 1
    assert runs[0]["total_tests"] == 5
    assert runs[0]["passed"] == 5

    assert len(
        test_repository.get_results(runs[0]["run_id"])
    ) == 5

    assert any(
        "Execution results saved to SQLite"
        in item.value
        for item in app.success
    )


def test_execution_displays_failed_results(
    dashboard_app, mocked_api, test_repository
):
    from unittest.mock import Mock

    app = open_execution_page(dashboard_app)

    response = Mock()
    response.status_code = 500
    response.json.return_value = {
        "error": "Internal server error"
    }

    mocked_api.return_value = response

    app.checkbox[0].set_value(True)
    app.button[0].click().run()

    assert not app.exception

    metrics = {
        metric.label: metric.value
        for metric in app.metric
    }

    assert metrics["Failed"] == "5"
    assert metrics["Passed"] == "0"
    assert metrics["Pass Rate"] == "0.00%"

    assert any(
        "Unsuccessful tests detected" in item.value
        for item in app.warning
    )

    assert test_repository.get_runs()[0]["failed"] == 5


def test_rerun_does_not_duplicate_execution(
    dashboard_app, mocked_api, test_repository
):
    app = open_execution_page(dashboard_app)

    configure_api_responses(app, mocked_api)

    app.checkbox[0].set_value(True)
    app.button[0].click().run()

    assert not app.exception

    app.run()

    assert not app.exception
    assert mocked_api.call_count == 5
    assert len(test_repository.get_runs()) == 1


def test_prepare_another_execution(
    dashboard_app, mocked_api, test_repository
):
    app = open_execution_page(dashboard_app)

    configure_api_responses(app, mocked_api)

    app.checkbox[0].set_value(True)
    app.button[0].click().run()

    assert not app.exception

    prepare_button = next(
        button for button in app.button
        if button.label == "Prepare Another Execution"
    )

    prepare_button.click().run()

    assert not app.exception

    assert "execution_results" not in app.session_state
    assert "current_run_id" not in app.session_state

    assert len(app.checkbox) == 1
    assert mocked_api.call_count == 5
    assert len(test_repository.get_runs()) == 1


def test_execution_revalidates_generated_suite(
    dashboard_app, mocked_api
):
    app = open_execution_page(dashboard_app)

    suite = app.session_state["generated_suite"]
    suite.test_cases[0].endpoint = "/unsafe"

    app.session_state["generated_suite"] = suite

    app.checkbox[0].set_value(True)
    app.button[0].click().run()

    assert not app.exception

    assert any(
        "Execution failed" in item.value
        for item in app.error
    )

    mocked_api.assert_not_called()


def open_failure_analysis_page(dashboard_app):
    app = dashboard_app.run()

    app.sidebar.radio[0].set_value(
        "Failure Analysis"
    ).run()

    assert not app.exception

    return app


def test_failure_analysis_empty_history(dashboard_app):
    app = open_failure_analysis_page(dashboard_app)

    assert any(
        "Execute a test suite before analyzing failures"
        in item.value
        for item in app.warning
    )


def test_failure_analysis_displays_failed_tests(
    dashboard_app, stored_run
):
    app = open_failure_analysis_page(dashboard_app)

    metrics = {
        metric.label: metric.value
        for metric in app.metric
    }

    assert metrics["Total Tests"] == "2"
    assert metrics["Failed"] == "1"
    assert metrics["Errors"] == "0"

    assert len(app.dataframe[0].value) == 1


@pytest.mark.smoke
def test_analyze_failed_execution(
    dashboard_app, stored_run
):
    app = open_failure_analysis_page(dashboard_app)

    app.button[0].click().run()

    assert not app.exception

    analyses = app.session_state["failure_analyses"]

    assert len(analyses) == 1
    assert analyses[0].test_id == "TC002"
    assert analyses[0].analysis_mode == "mock"
    assert analyses[0].possible_causes
    assert analyses[0].recommended_actions

    metrics = {
        metric.label: metric.value
        for metric in app.metric
    }

    assert metrics["Failures Analyzed"] == "1"


def test_failure_analysis_all_tests_passed(
    dashboard_app, test_repository, sample_requirement
):
    result = ResultModel(
        test_id="TC001",
        requirement_id=sample_requirement.requirement_id,
        title="Successful API request",
        method="GET",
        endpoint="/posts/1",
        status="passed",
        expected_status=200,
        actual_status=200,
        response_time_ms=100,
    )

    test_repository.save_run(
        sample_requirement, [result], "mock"
    )

    app = open_failure_analysis_page(dashboard_app)

    assert any(
        "All tests passed" in item.value
        for item in app.success
    )

    assert len(app.button) == 0


def test_failure_analysis_provider_error(
    dashboard_app, stored_run, monkeypatch
):
    from unittest.mock import Mock

    analyzer = Mock()
    analyzer.analyze.side_effect = RuntimeError(
        "Analysis unavailable"
    )

    monkeypatch.setattr(
        failure_analysis,
        "FailureAnalyzer",
        lambda: analyzer,
    )

    app = open_failure_analysis_page(dashboard_app)

    app.button[0].click().run()

    assert not app.exception

    assert any(
        "Analysis unavailable for: TC002" in item.value
        for item in app.warning
    )


def test_failure_analysis_initialization_error(
    dashboard_app, stored_run, monkeypatch
):
    from unittest.mock import Mock

    monkeypatch.setattr(
        failure_analysis,
        "FailureAnalyzer",
        Mock(side_effect=RuntimeError(
            "Provider initialization failed"
        )),
    )

    app = open_failure_analysis_page(dashboard_app)

    app.button[0].click().run()

    assert not app.exception

    assert any(
        "Unable to initialize failure analysis"
        in item.value
        for item in app.error
    )