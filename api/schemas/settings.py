
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SettingsPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    theme: Literal["dark", "light"] = "dark"
    language: Literal["English"] = "English"
    defaultSubject: Literal[
        "Python",
        "Java",
        "SQL",
        "Data Structures",
        "Machine Learning",
    ] = "Python"
    studyGoal: int = Field(default=2, ge=1, le=6)
    difficulty: Literal[
        "Beginner",
        "Intermediate",
        "Advanced",
    ] = "Intermediate"
    dailyReminders: bool = True
    quizNotifications: bool = True
    progressNotifications: bool = True
    soundEffects: bool = False


class SettingsResponse(BaseModel):
    status: str
    settings: SettingsPayload
    updated_at: str | None = None
