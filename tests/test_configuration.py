from unittest.mock import Mock

import pytest

import config.settings as settings
import core.test_generator as generator
import core.failure_analyzer as analyzer
import core.test_executor as executor

from ai.mock_provider import MockAIProvider
from ai.mock_failure_analyzer import MockFailureAnalyzer


pytestmark = pytest.mark.regression


@pytest.fixture
def valid_settings(monkeypatch):
    monkeypatch.setattr(settings, "AI_MODE", "mock")
    monkeypatch.setattr(settings, "REQUEST_TIMEOUT", 15)
    monkeypatch.setattr(settings, "LOG_LEVEL", "INFO")
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "")
    monkeypatch.setattr(settings, "OPENAI_MODEL", "")


@pytest.mark.smoke
def test_valid_mock_configuration(valid_settings):
    settings.validate_settings()


@pytest.mark.parametrize(
    "attribute,value,message",
    [
        ("AI_MODE", "invalid", "AI_MODE must be mock or live"),
        ("REQUEST_TIMEOUT", 0, "REQUEST_TIMEOUT must be positive"),
        ("REQUEST_TIMEOUT", -5, "REQUEST_TIMEOUT must be positive"),
        ("LOG_LEVEL", "INVALID", "Invalid logging level"),
    ],
)
def test_invalid_configuration(
    monkeypatch, valid_settings, attribute, value, message
):
    monkeypatch.setattr(settings, attribute, value)

    with pytest.raises(ValueError, match=message):
        settings.validate_settings()


def test_live_mode_requires_api_key(
    monkeypatch, valid_settings
):
    monkeypatch.setattr(settings, "AI_MODE", "live")

    with pytest.raises(ValueError, match="API key is required"):
        settings.validate_settings()


def test_live_mode_requires_model(
    monkeypatch, valid_settings
):
    monkeypatch.setattr(settings, "AI_MODE", "live")
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "test-key")

    with pytest.raises(ValueError, match="model is required"):
        settings.validate_settings()


def test_valid_live_configuration(
    monkeypatch, valid_settings
):
    monkeypatch.setattr(settings, "AI_MODE", "live")
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(settings, "OPENAI_MODEL", "test-model")

    settings.validate_settings()


@pytest.mark.parametrize(
    "module,component,mock_provider,live_provider",
    [
        (
            generator,
            generator.TestGenerator,
            MockAIProvider,
            "OpenAIProvider",
        ),
        (
            analyzer,
            analyzer.FailureAnalyzer,
            MockFailureAnalyzer,
            "OpenAIFailureAnalyzer",
        ),
    ],
)
class TestProviderSelection:

    def test_mock_provider(
        self, monkeypatch, module, component,
        mock_provider, live_provider
    ):
        monkeypatch.setattr(module, "AI_MODE", "mock")

        instance = component()

        assert isinstance(instance.provider, mock_provider)

    def test_live_provider(
        self, monkeypatch, module, component,
        mock_provider, live_provider
    ):
        monkeypatch.setattr(module, "AI_MODE", "live")

        provider = Mock()
        factory = Mock(return_value=provider)

        monkeypatch.setattr(module, live_provider, factory)

        instance = component()

        assert instance.provider is provider
        factory.assert_called_once_with()

    def test_invalid_provider_mode(
        self, monkeypatch, module, component,
        mock_provider, live_provider
    ):
        monkeypatch.setattr(module, "AI_MODE", "invalid")

        with pytest.raises(
            ValueError, match="Unsupported AI mode"
        ):
            component()


@pytest.mark.smoke
def test_executor_rejects_untrusted_base_url(monkeypatch):
    monkeypatch.setattr(
        executor,
        "API_BASE_URL",
        "https://untrusted.example.com",
    )

    with pytest.raises(
        ValueError, match="Untrusted API base URL"
    ):
        executor.TestExecutor()


@pytest.mark.parametrize("timeout", [-1, 0, 61])
def test_executor_rejects_invalid_timeout(
    monkeypatch, timeout
):
    monkeypatch.setattr(
        executor, "API_BASE_URL", executor.TRUSTED_BASE_URL
    )
    monkeypatch.setattr(executor, "REQUEST_TIMEOUT", timeout)

    with pytest.raises(
        ValueError, match="Request timeout must be between"
    ):
        executor.TestExecutor()


@pytest.mark.parametrize("timeout", [1, 60])
def test_executor_accepts_timeout_boundaries(
    monkeypatch, timeout
):
    monkeypatch.setattr(
        executor, "API_BASE_URL", executor.TRUSTED_BASE_URL
    )
    monkeypatch.setattr(executor, "REQUEST_TIMEOUT", timeout)

    instance = executor.TestExecutor()

    assert instance.timeout == timeout
    assert instance.base_url == executor.TRUSTED_BASE_URL