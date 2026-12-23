from pydantic import BaseModel, ConfigDict, Field


class Requirement(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    requirement_id: str = Field(min_length=1)
    title: str = Field(min_length=5)
    description: str = Field(min_length=10)
    acceptance_criteria: list[str] = Field(min_length=1)