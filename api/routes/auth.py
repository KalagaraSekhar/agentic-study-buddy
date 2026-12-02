
from fastapi import APIRouter, HTTPException, status
from fastapi import Depends
from api.services.auth_dependency import get_current_user
from api.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    AuthResponse,
)

from study_buddy.auth import (
    register_user,
    authenticate_user,
    initialize_auth_database,
)

from api.services.token_service import create_access_token

router = APIRouter()

initialize_auth_database()


@router.post(
    "/auth/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(payload: RegisterRequest):

    try:
        user = register_user(
            payload.username,
            payload.email,
            payload.password,
        )

        token = create_access_token(user["id"])

        return AuthResponse(
            status="success",
            message="Account created successfully.",
            access_token=token,
            user=user,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        ) from error


@router.post("/auth/login", response_model=AuthResponse)
async def login(payload: LoginRequest):

    user = authenticate_user(
        payload.email,
        payload.password,
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token = create_access_token(user["id"])

    return AuthResponse(
        status="success",
        message="Login successful.",
        access_token=token,
        user=user,
    )

@router.get("/auth/me")
async def get_my_profile(
    current_user: dict = Depends(get_current_user),
):
    return {
        "status": "success",
        "user": current_user,
    }