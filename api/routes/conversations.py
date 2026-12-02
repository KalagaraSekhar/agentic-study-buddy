
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from api.services.auth_dependency import get_current_user
from api.services import conversation_service


router = APIRouter()


class RenameConversationRequest(BaseModel):
    title: str = Field(min_length=1, max_length=100)


@router.post("/conversations", status_code=status.HTTP_201_CREATED)
def create_chat(current_user: dict = Depends(get_current_user)):
    return conversation_service.create_conversation(
        user_id=current_user["id"]
    )


@router.get("/conversations")
def get_chat_history(current_user: dict = Depends(get_current_user)):
    return conversation_service.list_conversations(
        user_id=current_user["id"]
    )


@router.get("/conversations/{conversation_id}")
def get_chat(
    conversation_id: str,
    current_user: dict = Depends(get_current_user),
):
    conversation = conversation_service.get_conversation(
        user_id=current_user["id"],
        conversation_id=conversation_id,
    )

    if conversation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found.",
        )

    return conversation


@router.patch("/conversations/{conversation_id}")
def rename_chat(
    conversation_id: str,
    payload: RenameConversationRequest,
    current_user: dict = Depends(get_current_user),
):
    updated = conversation_service.rename_conversation(
        user_id=current_user["id"],
        conversation_id=conversation_id,
        title=payload.title,
    )

    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found.",
        )

    return {"message": "Conversation renamed successfully."}


@router.delete("/conversations/{conversation_id}")
def delete_chat(
    conversation_id: str,
    current_user: dict = Depends(get_current_user),
):
    deleted = conversation_service.delete_conversation(
        user_id=current_user["id"],
        conversation_id=conversation_id,
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found.",
        )

    return {"message": "Conversation deleted successfully."}
