
from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        max_length=10000,
        description="Message sent to the AI Study Buddy",
    )

    conversation_id: str | None = Field(
        default=None,
        max_length=36,
        description="ID of the conversation being continued",
    )

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Message cannot be empty or whitespace.")

        return value


class ChatResponse(BaseModel):
    response: str
    request_id: str | None = None
    event_count: int = 0
    message_count: int = 0
    conversation_id: str
