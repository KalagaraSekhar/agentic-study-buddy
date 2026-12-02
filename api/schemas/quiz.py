
from pydantic import BaseModel, Field, field_validator


class QuizGenerateRequest(BaseModel):
    topic: str = Field(min_length=1, max_length=30)
    number_of_questions: int = Field(default=3, ge=1, le=10)
    difficulty: str = "mixed"

    @field_validator("topic")
    @classmethod
    def validate_topic(cls, value: str) -> str:
        value = value.strip().lower()

        if value not in {"python", "java", "sql"}:
            raise ValueError("Supported subjects: Python, Java, SQL.")

        return value

    @field_validator("difficulty")
    @classmethod
    def validate_difficulty(cls, value: str) -> str:
        value = value.strip().lower()

        if value not in {"easy", "medium", "hard", "mixed"}:
            raise ValueError("Difficulty must be easy, medium, hard, or mixed.")

        return value


class AdaptiveQuizRequest(BaseModel):
    topic: str = Field(min_length=1, max_length=30)
    number_of_questions: int = Field(default=5, ge=1, le=10)

    @field_validator("topic")
    @classmethod
    def validate_topic(cls, value: str) -> str:
        value = value.strip().lower()

        if value not in {"python", "java", "sql"}:
            raise ValueError("Supported subjects: Python, Java, SQL.")

        return value


class QuizEvaluateRequest(BaseModel):
    quiz_id: str = Field(min_length=1, max_length=100)
    answers: str = Field(min_length=1, max_length=500)

    @field_validator("quiz_id", "answers")
    @classmethod
    def validate_text(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty.")

        return value


class QuizResponse(BaseModel):
    status: str
    result: str
