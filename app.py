from __future__ import annotations

from typing import Literal, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from exceptions import AllProvidersFailedError
from provider_manager import ProviderManager, build_default_manager
from fastapi import HTTPException


app = FastAPI(
    title="Chatbot Multi-Provider API",
    description="FastAPI backend for the chatbot multi-provider framework.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

graph = None
checkpointer = None



@app.get("/")
async def home():
    return {
        "message": "Multi Provider AI Chatbot API",
        "status": "Running"
    }

manager: Optional[ProviderManager] = None


class Message(BaseModel):
    role: Literal["user", "assistant", "system"] = Field(..., example="user")
    content: str = Field(..., example="Hello, how are you?")


class ChatRequest(BaseModel):
    messages: list[Message]
    provider: Optional[str] = Field(
        None,
        description="Optional provider name to target directly. If omitted, the manager will use configured providers with failover.",
    )


class ChatResponse(BaseModel):
    provider: str
    text: str


@app.on_event("startup")
def startup_event() -> None:
    global manager
    manager = build_default_manager()


@app.on_event("shutdown")
def shutdown_event() -> None:
    if manager is not None:
        manager.shutdown()


@app.get("/providers")
def list_providers() -> list[dict]:
    if manager is None:
        raise HTTPException(status_code=503, detail="Provider manager not initialized.")
    return [
        {
            "name": provider.get_name(),
            "configured": provider.is_configured(),
            "capability": provider.capability.name,
        }
        for provider in manager._all_providers.values()
    ]


@app.get("/health")
def health() -> dict:
    if manager is None:
        raise HTTPException(status_code=503, detail="Provider manager not initialized.")
    return {"health_report": manager.health_report()}


@app.get("/stats")
def stats() -> dict:
    if manager is None:
        raise HTTPException(status_code=503, detail="Provider manager not initialized.")
    return manager.statistics()


import json

def _sse_stream(messages: list[dict], provider_name: Optional[str] = None):
    if manager is None:
        yield f"data: {json.dumps({'error': 'Provider manager not initialized'})}\n\n"
        yield "data: [DONE]\n\n"
        return

    try:
        if provider_name:
            provider = manager.get_provider(provider_name)
            if provider is None:
                yield f"data: {json.dumps({'error': 'Provider not found'})}\n\n"
                yield "data: [DONE]\n\n"
                return
            stream_source = provider.stream(messages)
        else:
            stream_source = manager.stream(messages)

        for chunk in stream_source:
            if chunk:
                yield f"data: {json.dumps(chunk)}\n\n"

    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"

    finally:
        yield "data: [DONE]\n\n"

@app.post("/chat/stream")
def chat_stream(request: ChatRequest):

    if manager is None:
        raise HTTPException(
            status_code=503,
            detail="Provider manager not initialized."
        )

    message_payload = [
        message.dict()
        for message in request.messages
    ]

    return StreamingResponse(
        _sse_stream(
            message_payload,
            provider_name=request.provider
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )



@app.get("/chats/{user_id}")
async def get_chats(user_id: str):

    try:
        chats = []

        # LangGraph postgres checkpointer se threads fetch karo
        threads = checkpointer.list_threads(
            user_id=user_id
        )


        for thread in threads:

            chats.append(
                {
                    "id": thread["thread_id"],
                    "title": thread.get(
                        "title",
                        "New Chat"
                    )
                }
            )


        return {
            "chats": chats
        }


    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )        
@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    if manager is None:
        raise HTTPException(status_code=503, detail="Provider manager not initialized.")

    message_payload = [message.dict() for message in request.messages]

    if request.provider:
        provider = manager.get_provider(request.provider)
        if provider is None:
            raise HTTPException(status_code=400, detail=f"Provider '{request.provider}' not found.")
        if not provider.is_configured():
            raise HTTPException(status_code=400, detail=f"Provider '{request.provider}' is not configured.")
        try:
            text = provider.invoke(message_payload)
        except Exception as exc:
            raise HTTPException(status_code=502, detail=str(exc))
        return ChatResponse(provider=provider.get_name(), text=text)

    try:
        text = manager.invoke(message_payload)
    except AllProvidersFailedError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    

    return ChatResponse(provider="failover", text=text)
