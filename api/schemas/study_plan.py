
from pydantic import BaseModel, Field, field_validator


class StudyPlanRequest(BaseModel):
    days: int = Field(ge=1, le=30)
    hours_per_day: float = Field(ge=1, le=12)
    topics: str = Field(min_length=1, max_length=1000)

    @field_validator("topics")
    @classmethod
    def validate_topics(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Topics cannot be empty.")

        return value.strip()


class StudyPlanResponse(BaseModel):
    status: str
    plan: str
