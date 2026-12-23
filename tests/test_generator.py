from unittest.mock import Mock

import pytest

from ai.mock_provider import MockAIProvider
from core.test_generator import TestGenerator as Generator


pytestmark = pytest.mark.regression


@pytest.mark.smoke
def test_mock_test_generation(sample_requirement):
    generator = Generator(provider=MockAIProvider())

    suite = generator.generate(sample_requirement)

    assert len(suite.test_cases) == 5
    assert suite.requirement == sample_requirement.title
    assert all(
        case.requirement_id == sample_requirement.requirement_id
        for case in suite.test_cases
    )


def test_generated_test_categories(sample_requirement):
    generator = Generator(provider=MockAIProvider())

    suite = generator.generate(sample_requirement)

    categories = {case.category for case in suite.test_cases}

    assert categories == {"positive", "negative", "boundary"}


def test_mock_provider_rejects_unknown_requirement(
    sample_requirement
):
    sample_requirement.requirement_id = "REQ999"

    generator = Generator(provider=MockAIProvider())

    with pytest.raises(ValueError):
        generator.generate(sample_requirement)


def test_provider_integration(sample_requirement, sample_suite):
    provider = Mock()
    provider.generate_test_cases.return_value = (
        sample_suite.model_dump_json()
    )

    generator = Generator(provider=provider)
    suite = generator.generate(sample_requirement)

    provider.generate_test_cases.assert_called_once_with(
        sample_requirement
    )

    assert suite == sample_suite


@pytest.mark.parametrize(
    "response",
    [
        "Invalid JSON response",
        "{}",
        '{"requirement": "API testing", "test_cases": []}',
    ],
)
def test_invalid_ai_response(sample_requirement, response):
    provider = Mock()
    provider.generate_test_cases.return_value = response

    generator = Generator(provider=provider)

    with pytest.raises(
        ValueError, match="structural validation"
    ):
        generator.generate(sample_requirement)


def test_ai_generated_duplicate_ids(
    sample_requirement, sample_suite
):
    sample_suite.test_cases[1].test_id = (
        sample_suite.test_cases[0].test_id
    )

    provider = Mock()
    provider.generate_test_cases.return_value = (
        sample_suite.model_dump_json()
    )

    generator = Generator(provider=provider)

    with pytest.raises(ValueError):
        generator.generate(sample_requirement)


def test_ai_generated_unsafe_endpoint(
    sample_requirement, sample_suite
):
    sample_suite.test_cases[0].endpoint = "/users/1"

    provider = Mock()
    provider.generate_test_cases.return_value = (
        sample_suite.model_dump_json()
    )

    generator = Generator(provider=provider)

    with pytest.raises(ValueError):
        generator.generate(sample_requirement)


def test_provider_failure(sample_requirement):
    provider = Mock()
    provider.generate_test_cases.side_effect = RuntimeError(
        "AI provider unavailable"
    )

    generator = Generator(provider=provider)

    with pytest.raises(
        RuntimeError, match="AI provider unavailable"
    ):
        generator.generate(sample_requirement)