from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class FailureAnalysis(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    test_id: str = Field(min_length=1)

    failure_type: Literal[
        "status_code_mismatch",
        "response_mismatch",
        "missing_response_field",
        "invalid_response_format",
        "timeout",
        "connection_error",
        "unexpected_redirect",
        "unknown",
    ]

    severity: Literal["high", "medium", "low"]

    summary: str = Field(min_length=10)

    possible_causes: list[str] = Field(min_length=1)

    recommended_actions: list[str] = Field(min_length=1)

    analysis_mode: Literal["mock", "live"]