
from contextlib import asynccontextmanager
import os

from fastapi import FastAPI
from api.routes import (
health, chat, study, quiz, memory,
performance, auth, conversations, settings,
)
from api.services.agent_service import AgentService
from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    from api.services.conversation_service import (
        initialize_conversation_database,
    )

    # Create parent tables before child tables that reference users(id).
    from study_buddy.auth import initialize_auth_database
    from study_buddy.memory import initialize_memory_database
    from study_buddy.performance import initialize_performance_database
    from study_buddy.settings import initialize_settings_database

    initialize_auth_database()
    initialize_memory_database()
    initialize_performance_database()
    initialize_conversation_database()
    initialize_settings_database()

    app.state.agent_service = AgentService()

    yield

    app.state.agent_service = None


app = FastAPI(
    title="NVIDIA Agentic Study Buddy API",
    description=(
        "REST API for an AI-powered study assistant "
        "built with NVIDIA Nemotron and NeMo Fabric."
    ),
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        ).split(",")
        if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    health.router,
    prefix="/api/v1",
    tags=["Health"],
)

app.include_router(
    chat.router,
    prefix="/api/v1",
    tags=["Chat"],
)

app.include_router(
    study.router,
    prefix="/api/v1",
    tags=["Study Planner"],
)

app.include_router(
    quiz.router,
    prefix="/api/v1",
    tags=["Quiz"],
)

app.include_router(
    memory.router,
    prefix="/api/v1",
    tags=["Memory"],
)

app.include_router(
    performance.router,
    prefix="/api/v1",
    tags=["Performance"],
)

app.include_router(auth.router, prefix="/api/v1", tags=["Authentication"])

app.include_router(
    conversations.router,
    prefix="/api/v1",
    tags=["Conversations"],
)

app.include_router(
    settings.router,
    prefix="/api/v1/settings",
    tags=["Settings"],
)


@app.get("/")
async def root():
    return {
        "message": "Welcome to NVIDIA Agentic Study Buddy API",
        "docs": "/docs",
        "health": "/api/v1/health",
        "chat": "/api/v1/chat",
    }
