from config.settings import BASE_DIR
from models.requirement import Requirement


MOCK_RESPONSE_PATH = BASE_DIR / "test_data" / "mock_test_cases.json"
MOCK_REQUIREMENT_PATH = BASE_DIR / "test_data" / "post_requirement.json"


class MockAIProvider:

    def generate_test_cases(self, requirement: Requirement) -> str:
        supported_requirement = Requirement.model_validate_json(
            MOCK_REQUIREMENT_PATH.read_text(encoding="utf-8")
        )

        if requirement != supported_requirement:
            raise ValueError(
                "Mock mode currently supports only the sample post requirement"
            )

        return MOCK_RESPONSE_PATH.read_text(encoding="utf-8")