from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class TestResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    test_id: str
    requirement_id: str
    title: str

    method: str
    endpoint: str

    status: Literal["passed", "failed", "error"]

    expected_status: int
    actual_status: int | None = None

    expected_response: dict[str, Any] | None = None
    actual_response: Any = None

    response_time_ms: float = Field(default=0, ge=0)

    failure_reason: str | None = None

    executed_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )