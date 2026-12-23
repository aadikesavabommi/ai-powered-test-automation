import logging

from pydantic import ValidationError

from ai.mock_provider import MockAIProvider
from ai.openai_provider import OpenAIProvider
from config.settings import AI_MODE
from core.test_validator import TestSuiteValidator
from models.requirement import Requirement
from models.test_case import TestSuite


logger = logging.getLogger(__name__)


class TestGenerator:

    def __init__(self, provider=None):

        if provider is not None:
            self.provider = provider

        elif AI_MODE == "mock":
            self.provider = MockAIProvider()

        elif AI_MODE == "live":
            self.provider = OpenAIProvider()

        else:
            raise ValueError(f"Unsupported AI mode: {AI_MODE}")

        self.validator = TestSuiteValidator()

    def generate(self, requirement: Requirement) -> TestSuite:

        logger.info(
            "Generating test cases for requirement %s",
            requirement.requirement_id,
        )

        raw_response = self.provider.generate_test_cases(requirement)

        try:
            suite = TestSuite.model_validate_json(raw_response)

        except ValidationError as exc:
            raise ValueError(
                "AI response failed structural validation"
            ) from exc

        errors = self.validator.validate(suite, requirement)

        if errors:
            raise ValueError(
                "Test suite validation failed:\n" + "\n".join(errors)
            )

        logger.info(
            "Successfully generated %d validated test cases",
            len(suite.test_cases),
        )

        return suite