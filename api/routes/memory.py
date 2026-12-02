
from fastapi import APIRouter, Depends, HTTPException, Query
from starlette.concurrency import run_in_threadpool

from api.schemas.memory import (
    MemorySaveRequest,
    MemoryResponse,
)
from api.services.auth_dependency import get_current_user
from study_buddy.memory import (
    save_memory_for_user,
    search_memory_for_user,
)
from study_buddy.memory import (
    list_memories_for_user,
    delete_memory_for_user,
)

router = APIRouter()


@router.post("/memory/save", response_model=MemoryResponse)
async def save_student_memory(
    payload: MemorySaveRequest,
    current_user: dict = Depends(get_current_user),
):
    try:
        result = await run_in_threadpool(
            save_memory_for_user,
            user_id=current_user["id"],
            category=payload.category,
            information=payload.information,
        )

        if result == "Memory storage error.":
            raise HTTPException(
                status_code=500,
                detail="Memory saving failed.",
            )

        return MemoryResponse(
            status="success",
            result=result,
        )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Memory saving failed.",
        ) from error


@router.get("/memory/search", response_model=MemoryResponse)
async def search_student_memory(
    query: str = Query(min_length=1, max_length=200),
    current_user: dict = Depends(get_current_user),
):
    if not query.strip():
        raise HTTPException(
            status_code=422,
            detail="Search query cannot be empty.",
        )

    try:
        result = await run_in_threadpool(
            search_memory_for_user,
            user_id=current_user["id"],
            query=query.strip(),
        )

        if result == "Memory retrieval error.":
            raise HTTPException(
                status_code=500,
                detail="Memory search failed.",
            )

        return MemoryResponse(
            status="success",
            result=result,
        )

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Memory search failed.",
        ) from error


@router.get("/memory/list")
async def list_student_memories(
    current_user: dict = Depends(get_current_user),
):
    try:
        memories = await run_in_threadpool(
            list_memories_for_user,
            user_id=current_user["id"],
        )

        return {
            "status": "success",
            "total": len(memories),
            "memories": memories,
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Could not load saved memories.",
        ) from error


@router.delete("/memory/{memory_id}")
async def delete_student_memory(
    memory_id: int,
    current_user: dict = Depends(get_current_user),
):
    try:
        deleted = await run_in_threadpool(
            delete_memory_for_user,
            user_id=current_user["id"],
            memory_id=memory_id,
        )

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Memory not found.",
            )

        return {
            "status": "success",
            "result": "Memory deleted successfully.",
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Memory deletion failed.",
        ) from error
