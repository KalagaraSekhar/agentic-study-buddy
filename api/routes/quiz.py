
from fastapi import APIRouter, HTTPException
from starlette.concurrency import run_in_threadpool
from fastapi import APIRouter, HTTPException, Depends
from api.services.auth_dependency import get_current_user

from api.schemas.quiz import (
    QuizGenerateRequest,
    AdaptiveQuizRequest,
    QuizEvaluateRequest,
    QuizResponse,
)

from study_buddy.quiz_generator import (
    quiz_generator,
    adaptive_quiz_generator,
    evaluate_quiz,
)

router = APIRouter()


@router.post("/quiz/generate", response_model=QuizResponse)
async def generate_quiz(payload: QuizGenerateRequest,current_user: dict = Depends(get_current_user),):
    try:
        result = await run_in_threadpool(
            quiz_generator.invoke,
            {
                "topic": payload.topic,
                "number_of_questions": payload.number_of_questions,
                "difficulty": payload.difficulty,
                "user_id": current_user["id"],
            },
        )

        return QuizResponse(status="success", result=result)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Quiz generation failed: {error}",
        ) from error


@router.post("/quiz/adaptive", response_model=QuizResponse)
async def generate_adaptive_quiz(payload: AdaptiveQuizRequest,current_user: dict = Depends(get_current_user),):
    try:
        result = await run_in_threadpool(
            adaptive_quiz_generator.invoke,
            {
                "topic": payload.topic,
                "number_of_questions": payload.number_of_questions,
                "user_id": current_user["id"],
            },
        )

        return QuizResponse(status="success", result=result)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Adaptive quiz generation failed: {error}",
        ) from error


@router.post("/quiz/evaluate", response_model=QuizResponse)
async def evaluate_student_quiz(payload: QuizEvaluateRequest,current_user: dict = Depends(get_current_user),):
    try:
        result = await run_in_threadpool(
            evaluate_quiz.invoke,
            {
                "quiz_id": payload.quiz_id,
                "answers": payload.answers,
                "user_id": current_user["id"],
            },
        )

        return QuizResponse(status="success", result=result)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Quiz evaluation failed: {error}",
        ) from error
