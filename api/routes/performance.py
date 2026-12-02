
from fastapi import APIRouter, Depends, HTTPException, Query
from starlette.concurrency import run_in_threadpool

from api.schemas.performance import PerformanceResponse
from api.services.auth_dependency import get_current_user
from study_buddy.performance import performance_dashboard_for_user

from study_buddy.performance import (
    performance_report_for_user,
    topic_performance_report_for_user,
)
from api.schemas.performance import (
    PerformanceResponse,
    PerformanceDashboardResponse,
)

router = APIRouter()


@router.get(
    "/performance/overall",
    response_model=PerformanceResponse,
)
async def get_overall_performance(
    current_user: dict = Depends(get_current_user),
):
    try:
        result = await run_in_threadpool(
            performance_report_for_user,
            user_id=current_user["id"],
        )

        return PerformanceResponse(
            status="success",
            report=result,
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Performance report generation failed.",
        ) from error


@router.get(
    "/performance/topics",
    response_model=PerformanceResponse,
)
async def get_topic_performance(
    topic: str = Query(default="", max_length=30),
    current_user: dict = Depends(get_current_user),
):
    if topic and topic.strip().lower() not in {
        "python", "java", "sql"
    }:
        raise HTTPException(
            status_code=422,
            detail="Supported subjects: Python, Java, SQL.",
        )

    try:
        result = await run_in_threadpool(
            topic_performance_report_for_user,
            user_id=current_user["id"],
            topic=topic.strip(),
        )

        return PerformanceResponse(
            status="success",
            report=result,
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Topic performance report generation failed.",
        ) from error


@router.get(
    "/performance/dashboard",
    response_model=PerformanceDashboardResponse,
)
async def get_performance_dashboard(
    current_user: dict = Depends(get_current_user),
):
    try:
        result = await run_in_threadpool(
            performance_dashboard_for_user,
            user_id=current_user["id"],
        )

        return PerformanceDashboardResponse(
            status="success",
            **result,
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Dashboard performance retrieval failed.",
        ) from error
