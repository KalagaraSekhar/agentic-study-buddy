
from fastapi import APIRouter, Depends, HTTPException, Request, status

from api.schemas.chat import ChatRequest, ChatResponse
from api.services.agent_service import AgentService
from api.services.auth_dependency import get_current_user
from api.services import conversation_service

router = APIRouter()


@router.post(
    "/chat",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
)
async def chat_with_agent(
    payload: ChatRequest,
    request: Request,
    current_user: dict = Depends(get_current_user),
):
    agent_service: AgentService | None = getattr(
        request.app.state,
        "agent_service",
        None,
    )

    if agent_service is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI agent service is not initialized.",
        )

    user_id = current_user["id"]
    conversation_id = payload.conversation_id

    try:
        if conversation_id:
            conversation = conversation_service.get_conversation(
                user_id=user_id,
                conversation_id=conversation_id,
            )

            if conversation is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Conversation not found.",
                )
        else:
            conversation = conversation_service.create_conversation(
                user_id=user_id,
            )
            conversation_id = conversation["id"]

        conversation_service.add_message(
            user_id=user_id,
            conversation_id=conversation_id,
            role="user",
            content=payload.message,
        )

        result = await agent_service.chat(
            message=payload.message,
            user_id=user_id,
        )

        if not result.get("response"):
            raise RuntimeError("AI agent returned an empty response.")

        conversation_service.add_message(
            user_id=user_id,
            conversation_id=conversation_id,
            role="assistant",
            content=result["response"],
        )

        return ChatResponse(
            **result,
            conversation_id=conversation_id,
        )

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error

    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI agent request failed.",
        ) from error
