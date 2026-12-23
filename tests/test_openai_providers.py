from unittest.mock import Mock

import pytest
from openai import OpenAIError
from pydantic import ValidationError

import ai.openai_provider as generation_module
import ai.openai_failure_analyzer as analysis_module

from ai.openai_provider import OpenAIProvider
from ai.openai_failure_analyzer import OpenAIFailureAnalyzer
from models.failure_analysis import FailureAnalysis
from models.test_result import TestResult as ResultModel


pytestmark = pytest.mark.regression


@pytest.fixture(autouse=True)
def configure_mock_model(monkeypatch):
    monkeypatch.setattr(
        generation_module, "OPENAI_MODEL", "mock-model"
    )
    monkeypatch.setattr(
        analysis_module, "OPENAI_MODEL", "mock-model"
    )


@pytest.fixture
def mock_client():
    return Mock()


@pytest.fixture
def failed_result():
    return ResultModel(
        test_id="TC001",
        requirement_id="REQ001",
        title="Validate API response",
        method="GET",
        endpoint="/posts/1",
        status="failed",
        expected_status=200,
        actual_status=500,
        response_time_ms=150,
        actual_response={"private_data": "synthetic-private-value"},
        failure_reason="synthetic-private-diagnostic",
    )


@pytest.fixture
def sample_analysis():
    return FailureAnalysis(
        test_id="TC001",
        failure_type="status_code_mismatch",
        severity="high",
        summary="The API returned an unexpected HTTP status.",
        possible_causes=["Unexpected server behaviour"],
        recommended_actions=["Review the API execution logs"],
        analysis_mode="live",
    )


def set_response(client, output, status="completed"):
    client.responses.create.return_value = Mock(
        status=status,
        output_text=output,
    )


@pytest.mark.smoke
def test_successful_openai_generation(
    mock_client, sample_requirement, sample_suite
):
    output = sample_suite.model_dump_json()
    set_response(mock_client, f"  {output}  ")

    provider = OpenAIProvider(client=mock_client)

    assert provider.generate_test_cases(sample_requirement) == output

    mock_client.responses.create.assert_called_once()

    arguments = mock_client.responses.create.call_args.kwargs

    assert arguments["model"] == "mock-model"
    assert arguments["store"] is False
    assert arguments["max_output_tokens"] == 6000
    assert sample_requirement.requirement_id in arguments["input"]
    assert "Only generate GET requests" in arguments["instructions"]


@pytest.mark.parametrize("status", ["incomplete", "failed"])
def test_incomplete_generation(
    mock_client, sample_requirement, status
):
    set_response(mock_client, "{}", status)

    provider = OpenAIProvider(client=mock_client)

    with pytest.raises(ValueError, match="did not complete"):
        provider.generate_test_cases(sample_requirement)


@pytest.mark.parametrize("output", ["", "   "])
def test_empty_generation_response(
    mock_client, sample_requirement, output
):
    set_response(mock_client, output)

    provider = OpenAIProvider(client=mock_client)

    with pytest.raises(ValueError, match="empty response"):
        provider.generate_test_cases(sample_requirement)


def test_generation_sdk_error(mock_client, sample_requirement):
    mock_client.responses.create.side_effect = OpenAIError(
        "Simulated SDK failure"
    )

    provider = OpenAIProvider(client=mock_client)

    with pytest.raises(
        RuntimeError, match="test generation request failed"
    ):
        provider.generate_test_cases(sample_requirement)


@pytest.mark.parametrize(
    "module, provider_class",
    [
        (generation_module, OpenAIProvider),
        (analysis_module, OpenAIFailureAnalyzer),
    ],
)
def test_missing_model_configuration(
    monkeypatch, mock_client, module, provider_class
):
    monkeypatch.setattr(module, "OPENAI_MODEL", "")

    with pytest.raises(ValueError, match="model is not configured"):
        provider_class(client=mock_client)


@pytest.mark.parametrize(
    "module, provider_class",
    [
        (generation_module, OpenAIProvider),
        (analysis_module, OpenAIFailureAnalyzer),
    ],
)
def test_missing_api_key(
    monkeypatch, module, provider_class
):
    monkeypatch.setattr(module, "OPENAI_API_KEY", "")

    with pytest.raises(ValueError, match="API key is not configured"):
        provider_class()


@pytest.mark.parametrize(
    "module, provider_class",
    [
        (generation_module, OpenAIProvider),
        (analysis_module, OpenAIFailureAnalyzer),
    ],
)
def test_sdk_client_configuration(
    monkeypatch, module, provider_class
):
    sdk_constructor = Mock()

    monkeypatch.setattr(module, "OPENAI_API_KEY", "dummy-test-key")
    monkeypatch.setattr(module, "OpenAI", sdk_constructor)

    provider = provider_class()

    sdk_constructor.assert_called_once_with(
        api_key="dummy-test-key",
        timeout=60.0,
        max_retries=1,
    )

    assert provider.client is sdk_constructor.return_value


@pytest.mark.smoke
def test_successful_openai_failure_analysis(
    mock_client, failed_result, sample_analysis
):
    set_response(
        mock_client, sample_analysis.model_dump_json()
    )

    provider = OpenAIFailureAnalyzer(client=mock_client)

    analysis = provider.analyze(failed_result)

    assert analysis == sample_analysis

    mock_client.responses.create.assert_called_once()

    arguments = mock_client.responses.create.call_args.kwargs

    assert arguments["model"] == "mock-model"
    assert arguments["store"] is False
    assert arguments["max_output_tokens"] == 2500


def test_sensitive_evidence_excluded(
    mock_client, failed_result, sample_analysis
):
    set_response(
        mock_client, sample_analysis.model_dump_json()
    )

    provider = OpenAIFailureAnalyzer(client=mock_client)
    provider.analyze(failed_result)

    prompt = mock_client.responses.create.call_args.kwargs["input"]

    assert "synthetic-private-value" not in prompt
    assert "synthetic-private-diagnostic" not in prompt
    assert failed_result.test_id in prompt
    assert "actual_status" in prompt


def test_passed_result_not_sent_to_openai(
    mock_client, failed_result
):
    failed_result.status = "passed"

    provider = OpenAIFailureAnalyzer(client=mock_client)

    with pytest.raises(ValueError, match="Passed tests"):
        provider.analyze(failed_result)

    mock_client.responses.create.assert_not_called()


def test_incomplete_failure_analysis(
    mock_client, failed_result
):
    set_response(mock_client, "{}", "incomplete")

    provider = OpenAIFailureAnalyzer(client=mock_client)

    with pytest.raises(ValueError, match="did not complete"):
        provider.analyze(failed_result)


@pytest.mark.parametrize("output", ["Invalid JSON", "{}"])
def test_invalid_failure_analysis(
    mock_client, failed_result, output
):
    set_response(mock_client, output)

    provider = OpenAIFailureAnalyzer(client=mock_client)

    with pytest.raises(ValidationError):
        provider.analyze(failed_result)


def test_mismatched_analysis_id(
    mock_client, failed_result, sample_analysis
):
    sample_analysis.test_id = "TC999"

    set_response(
        mock_client, sample_analysis.model_dump_json()
    )

    provider = OpenAIFailureAnalyzer(client=mock_client)

    with pytest.raises(ValueError, match="test ID does not match"):
        provider.analyze(failed_result)


def test_incorrect_analysis_mode(
    mock_client, failed_result, sample_analysis
):
    sample_analysis.analysis_mode = "mock"

    set_response(
        mock_client, sample_analysis.model_dump_json()
    )

    provider = OpenAIFailureAnalyzer(client=mock_client)

    with pytest.raises(ValueError, match="Incorrect failure analysis mode"):
        provider.analyze(failed_result)


def test_failure_analysis_sdk_error(
    mock_client, failed_result
):
    mock_client.responses.create.side_effect = OpenAIError(
        "Simulated SDK failure"
    )

    provider = OpenAIFailureAnalyzer(client=mock_client)

    with pytest.raises(
        RuntimeError, match="failure analysis request failed"
    ):
        provider.analyze(failed_result)