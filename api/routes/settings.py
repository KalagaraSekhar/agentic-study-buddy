
from fastapi import APIRouter, Depends, HTTPException
from starlette.concurrency import run_in_threadpool

from api.schemas.settings import SettingsPayload, SettingsResponse
from api.services.auth_dependency import get_current_user

from study_buddy.settings import (
    get_user_settings,
    save_user_settings,
    reset_user_settings,
)

router = APIRouter()


@router.get("", response_model=SettingsResponse)
async def read_settings(
    current_user: dict = Depends(get_current_user),
):
    try:
        result = await run_in_threadpool(
            get_user_settings,
            current_user["id"],
        )

        return SettingsResponse(
            status="success",
            settings=result["settings"],
            updated_at=result["updated_at"],
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve settings.",
        ) from error


@router.put("", response_model=SettingsResponse)
async def update_settings(
    payload: SettingsPayload,
    current_user: dict = Depends(get_current_user),
):
    try:
        result = await run_in_threadpool(
            save_user_settings,
            current_user["id"],
            payload.model_dump(),
        )

        return SettingsResponse(
            status="success",
            settings=result["settings"],
            updated_at=result["updated_at"],
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Could not save settings.",
        ) from error


@router.post("/reset", response_model=SettingsResponse)
async def reset_settings(
    current_user: dict = Depends(get_current_user),
):
    try:
        result = await run_in_threadpool(
            reset_user_settings,
            current_user["id"],
        )

        return SettingsResponse(
            status="success",
            settings=result["settings"],
            updated_at=result["updated_at"],
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Could not reset settings.",
        ) from error
