
from pydantic import BaseModel


class PerformanceResponse(BaseModel):
    status: str
    report: str


class DashboardSubject(BaseModel):
    topic: str
    quiz_attempts: int
    total_questions: int
    correct_answers: int
    accuracy: float


class DashboardRecentQuiz(BaseModel):
    topic: str
    total_questions: int
    correct_answers: int
    score_percent: float
    created_at: str


class PerformanceDashboardResponse(BaseModel):
    status: str
    total_quizzes: int
    total_questions: int
    correct_answers: int
    overall_accuracy: float
    subjects_practiced: int
    subjects: list[DashboardSubject]
    recent_quizzes: list[DashboardRecentQuiz]
