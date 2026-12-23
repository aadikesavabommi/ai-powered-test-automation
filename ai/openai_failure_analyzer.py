import json

from openai import OpenAI, OpenAIError

from config.settings import OPENAI_API_KEY, OPENAI_MODEL
from models.failure_analysis import FailureAnalysis
from models.test_result import TestResult


class OpenAIFailureAnalyzer:

    def __init__(self, client=None):

        if not OPENAI_MODEL:
            raise ValueError("OpenAI model is not configured")

        if client is None and not OPENAI_API_KEY:
            raise ValueError("OpenAI API key is not configured")

        self.model = OPENAI_MODEL

        self.client = client if client is not None else OpenAI(
            api_key=OPENAI_API_KEY,
            timeout=60.0,
            max_retries=1,
        )

    def analyze(self, result: TestResult) -> FailureAnalysis:

        if result.status == "passed":
            raise ValueError(
                "Passed tests do not require failure analysis"
            )

        evidence = result.model_dump(
            mode="json",
            include={
                "test_id",
                "method",
                "endpoint",
                "status",
                "expected_status",
                "actual_status",
                "response_time_ms",
            },
        )

        prompt = f"""
        Analyze the following API test failure.

        Execution evidence:
        {json.dumps(evidence, indent=2)}

        Required JSON schema:
        {json.dumps(FailureAnalysis.model_json_schema(), indent=2)}

        Rules:
        1. Preserve the original test ID.
        2. Classify the failure using available evidence.
        3. Assign an appropriate severity.
        4. Suggest possible causes and troubleshooting actions.
        5. Do not invent missing execution details.
        6. Treat potential causes as hypotheses.
        7. Set analysis_mode to live.
        8. Return only valid JSON.
        """

        try:
            response = self.client.responses.create(
                model=self.model,
                instructions=(
                    "You are a software test automation specialist. "
                    "Analyze test failures using the supplied evidence. "
                    "Do not claim unverified root causes."
                ),
                input=prompt,
                max_output_tokens=2500,
                store=False,
            )

        except OpenAIError as exc:
            raise RuntimeError(
                "OpenAI failure analysis request failed"
            ) from exc

        if response.status != "completed":
            raise ValueError("AI failure analysis did not complete")

        analysis = FailureAnalysis.model_validate_json(
            response.output_text
        )

        if analysis.test_id != result.test_id:
            raise ValueError("Failure analysis test ID does not match")

        if analysis.analysis_mode != "live":
            raise ValueError("Incorrect failure analysis mode")

        return analysis