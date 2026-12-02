
from fastapi import APIRouter, Depends, HTTPException
from starlette.concurrency import run_in_threadpool

from api.schemas.study_plan import (
    StudyPlanRequest,
    StudyPlanResponse,
)
from api.services.auth_dependency import get_current_user
from study_buddy.study_planner import study_planner

router = APIRouter()


@router.post(
    "/study/plan",
    response_model=StudyPlanResponse,
)
async def create_study_plan(
    payload: StudyPlanRequest,
    current_user: dict = Depends(get_current_user),
):
    try:
        plan = await run_in_threadpool(
            study_planner.invoke,
            {
                "days": payload.days,
                "hours_per_day": payload.hours_per_day,
                "topics": payload.topics,
            },
        )

        return StudyPlanResponse(
            status="success",
            plan=plan,
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Study plan generation failed.",
        ) from error
