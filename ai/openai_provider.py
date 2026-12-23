from openai import OpenAI, OpenAIError

from config.settings import OPENAI_API_KEY, OPENAI_MODEL
from models.requirement import Requirement
from prompts.test_generation import (
    SYSTEM_PROMPT,
    build_test_generation_prompt,
)


class OpenAIProvider:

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

    def generate_test_cases(self, requirement: Requirement) -> str:
        prompt = build_test_generation_prompt(requirement)

        instructions = SYSTEM_PROMPT + """
        Only generate GET requests for /posts/{id}.
        Do not generate request bodies.
        Generate no more than 50 test cases.
        Set the requirement field to the original requirement title.
        """

        try:
            response = self.client.responses.create(
                model=self.model,
                instructions=instructions,
                input=prompt,
                max_output_tokens=6000,
                store=False,
            )

        except OpenAIError as exc:
            raise RuntimeError(
                "OpenAI test generation request failed"
            ) from exc

        if response.status != "completed":
            raise ValueError("AI response did not complete")

        output = response.output_text.strip()

        if not output:
            raise ValueError("OpenAI returned an empty response")

        return output