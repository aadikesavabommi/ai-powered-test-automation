from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class TestCase(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    test_id: str = Field(min_length=1)
    requirement_id: str = Field(min_length=1)
    title: str = Field(min_length=5)
    description: str = Field(min_length=10)

    category: Literal["positive", "negative", "boundary"]
    priority: Literal["high", "medium", "low"]

    method: Literal["GET", "POST", "PUT", "PATCH", "DELETE"]
    endpoint: str = Field(min_length=1, pattern=r"^/")

    request_body: dict[str, Any] | None = None

    expected_status: int = Field(ge=100, le=599)
    expected_response: dict[str, Any] | None = None


class TestSuite(BaseModel):
    model_config = ConfigDict(extra="forbid")

    requirement: str = Field(min_length=10)
    test_cases: list[TestCase] = Field(min_length=1)