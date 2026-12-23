import logging

from ai.mock_failure_analyzer import MockFailureAnalyzer
from ai.openai_failure_analyzer import OpenAIFailureAnalyzer
from config.settings import AI_MODE
from models.failure_analysis import FailureAnalysis
from models.test_result import TestResult


logger = logging.getLogger(__name__)


class FailureAnalyzer:

    def __init__(self, provider=None):

        if provider is not None:
            self.provider = provider

        elif AI_MODE == "mock":
            self.provider = MockFailureAnalyzer()

        elif AI_MODE == "live":
            self.provider = OpenAIFailureAnalyzer()

        else:
            raise ValueError(f"Unsupported AI mode: {AI_MODE}")

    def analyze(self, result: TestResult) -> FailureAnalysis:

        if result.status == "passed":
            raise ValueError(
                "Passed tests do not require failure analysis"
            )

        logger.info("Analyzing failure for %s", result.test_id)

        analysis = self.provider.analyze(result)

        analysis = FailureAnalysis.model_validate(
            analysis.model_dump()
        )

        if analysis.test_id != result.test_id:
            raise ValueError("Failure analysis test ID does not match")

        logger.info(
            "%s | Failure type: %s | Severity: %s",
            analysis.test_id,
            analysis.failure_type,
            analysis.severity,
        )

        return analysis

    def analyze_results(
        self,
        results: list[TestResult],
    ) -> list[FailureAnalysis]:

        analyses = []

        for result in results:
            if result.status in {"failed", "error"}:
                analyses.append(self.analyze(result))

        logger.info(
            "Analyzed %d unsuccessful test results",
            len(analyses),
        )

        return analyses