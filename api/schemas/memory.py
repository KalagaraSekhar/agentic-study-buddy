
from pydantic import BaseModel, Field, field_validator


class MemorySaveRequest(BaseModel):
    category: str = Field(min_length=1, max_length=100)
    information: str = Field(min_length=1, max_length=2000)

    @field_validator("category", "information")
    @classmethod
    def validate_text(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty.")

        return value


class MemorySearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=200)

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Search query cannot be empty.")

        return value


class MemoryResponse(BaseModel):
    status: str
    result: str
