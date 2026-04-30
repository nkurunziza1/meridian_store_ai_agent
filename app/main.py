from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any

import os

from agents.tracing import set_tracing_disabled
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .catalog import catalog_public_rows
from .meridian_tools import meridian_tool_cards
from .session_manager import SessionManager
from .settings import Settings


def _stdio_mcp_blocked() -> bool:
    return bool(os.getenv("VERCEL", "").strip()) or os.getenv("DISABLE_MCP", "").lower() in (
        "1",
        "true",
        "yes",
    )


class PreviewToolsBody(BaseModel):
    server_ids: list[str] = Field(default_factory=list)


class CreateSessionBody(BaseModel):
    server_ids: list[str] = Field(default_factory=list)


class ChatTurn(BaseModel):
    role: str
    content: str


class ChatBody(BaseModel):
    messages: list[ChatTurn]


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    mgr: SessionManager = app.state.session_manager
    await mgr.dispose_all()


def create_app() -> FastAPI:
    settings = Settings.load()
    tracing_off = os.getenv("OPENAI_AGENTS_DISABLE_TRACING", "").lower() in (
        "1",
        "true",
        "yes",
    )
    if tracing_off or settings.provider == "openrouter":
        set_tracing_disabled(True)
    manager = SessionManager(settings)

    app_title = os.getenv("APP_TITLE", "Meridian Assistant API").strip() or "Meridian Assistant API"
    app = FastAPI(title=app_title, version="0.1.0", lifespan=lifespan)
    app.state.session_manager = manager

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health")
    async def health() -> dict[str, str]:
        return {"status": "ok", "provider": settings.provider}

    @app.get("/api/catalog")
    async def get_catalog(include_tools: bool = False) -> dict[str, Any]:
        rows = catalog_public_rows(manager.catalog())
        if include_tools and rows and not _stdio_mcp_blocked():
            try:
                ids = [str(r["id"]) for r in rows]
                previews = await manager.preview_tools(ids)
                by_id = {p["id"]: p["tools"] for p in previews}
                for r in rows:
                    r["tools"] = by_id.get(r["id"], [])
            except Exception as e:
                raise HTTPException(500, detail=str(e)) from e
        elif include_tools and rows and _stdio_mcp_blocked():
            for r in rows:
                r["tools"] = []
        return {"mcp_servers": rows, "meridian_tools": meridian_tool_cards()}

    @app.get("/api/mcp/servers")
    async def list_mcp_servers(include_tools: bool = False) -> dict[str, Any]:
        rows = catalog_public_rows(manager.catalog())
        if include_tools and rows and not _stdio_mcp_blocked():
            try:
                ids = [str(r["id"]) for r in rows]
                previews = await manager.preview_tools(ids)
                by_id = {p["id"]: p["tools"] for p in previews}
                for r in rows:
                    r["tools"] = by_id.get(r["id"], [])
            except Exception as e:
                raise HTTPException(500, detail=str(e)) from e
        elif include_tools and rows and _stdio_mcp_blocked():
            for r in rows:
                r["tools"] = []
        return {"servers": rows}

    @app.post("/api/mcp/preview-tools")
    async def preview_tools(body: PreviewToolsBody) -> dict[str, Any]:
        if _stdio_mcp_blocked():
            return {"servers": []}
        if not body.server_ids:
            return {"servers": []}
        try:
            discovered = await manager.preview_tools(body.server_ids)
        except KeyError as e:
            raise HTTPException(400, detail=f"Unknown server: {e}") from e
        except Exception as e:
            raise HTTPException(500, detail=str(e)) from e
        return {"servers": discovered}

    @app.post("/api/sessions")
    async def create_session(body: CreateSessionBody) -> dict[str, Any]:
        try:
            ids = [] if _stdio_mcp_blocked() else list(body.server_ids)
            ps = await manager.create_session(ids)
        except KeyError as e:
            raise HTTPException(400, detail=f"Unknown server: {e}") from e
        except Exception as e:
            raise HTTPException(500, detail=str(e)) from e
        return {"session_id": ps.session_id, "server_ids": ps.server_ids}

    @app.delete("/api/sessions/{session_id}")
    async def delete_session(session_id: str) -> dict[str, str]:
        await manager.close_session(session_id)
        return {"status": "closed"}

    @app.post("/api/sessions/{session_id}/messages")
    async def post_message(session_id: str, body: ChatBody) -> dict[str, str]:
        try:
            payload = [t.model_dump() for t in body.messages]
            reply = await manager.chat(session_id, payload)
        except KeyError:
            raise HTTPException(404, detail="Session not found or expired.") from None
        except ValueError as e:
            raise HTTPException(400, detail=str(e)) from e
        except Exception as e:
            raise HTTPException(500, detail=str(e)) from e
        return {"reply": reply}

    return app


app = create_app()
