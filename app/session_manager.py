from __future__ import annotations

import asyncio
import uuid
from contextlib import AsyncExitStack
from dataclasses import dataclass, field
from typing import Any, cast

from agents import Agent, Runner
from agents.items import TResponseInputItem
from agents.mcp import MCPServerStdio

from . import meridian_store
from .catalog import McpCatalog, McpServerSpec, load_catalog
from .meridian_tools import MERIDIAN_INSTRUCTIONS, MERIDIAN_TOOLS
from .settings import Settings


def _user_message_item(content: str) -> TResponseInputItem:
    return cast(
        TResponseInputItem,
        {
            "type": "message",
            "role": "user",
            "content": [{"type": "input_text", "text": content}],
        },
    )


def _assistant_history_item(content: str) -> TResponseInputItem:
    return cast(
        TResponseInputItem,
        {
            "type": "message",
            "id": f"hist_{uuid.uuid4().hex[:24]}",
            "role": "assistant",
            "status": "completed",
            "content": [
                {
                    "type": "output_text",
                    "text": content,
                    "annotations": [],
                }
            ],
        },
    )


def _tool_summary(tool: Any) -> dict[str, Any]:
    return {
        "name": getattr(tool, "name", None),
        "description": getattr(tool, "description", None) or "",
        "input_schema": getattr(tool, "inputSchema", None) or getattr(tool, "input_schema", None),
    }


@dataclass
class PlayerSession:
    session_id: str
    server_ids: list[str]
    stack: AsyncExitStack
    agent: Agent
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)


class SessionManager:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        meridian_store.set_catalog_path(settings.meridian_catalog_path)
        self._catalog: McpCatalog = load_catalog(settings.mcp_servers_json_path)
        self._sessions: dict[str, PlayerSession] = {}
        self._map_lock = asyncio.Lock()

    def catalog(self) -> McpCatalog:
        return self._catalog

    def _spec(self, server_id: str) -> McpServerSpec:
        for s in self._catalog.servers:
            if s.id == server_id:
                return s
        raise KeyError(server_id)

    async def preview_tools(self, server_ids: list[str]) -> list[dict[str, Any]]:
        if not server_ids:
            return []
        for sid in server_ids:
            self._spec(sid)
        stack = AsyncExitStack()
        try:
            out: list[dict[str, Any]] = []
            for sid in server_ids:
                spec = self._spec(sid)
                srv = await stack.enter_async_context(
                    MCPServerStdio(
                        params={"command": spec.command, "args": spec.args},
                        client_session_timeout_seconds=120,
                    )
                )
                tools = await srv.list_tools()
                out.append({"id": sid, "tools": [_tool_summary(t) for t in tools]})
            return out
        finally:
            await stack.aclose()

    async def create_session(self, server_ids: list[str]) -> PlayerSession:
        for sid in server_ids:
            self._spec(sid)
        stack = AsyncExitStack()
        mcp_servers: list[Any] = []
        try:
            for sid in server_ids:
                spec = self._spec(sid)
                srv = await stack.enter_async_context(
                    MCPServerStdio(
                        params={"command": spec.command, "args": spec.args},
                        client_session_timeout_seconds=120,
                    )
                )
                mcp_servers.append(srv)
            agent = Agent(
                name="meridian_assistant",
                instructions=MERIDIAN_INSTRUCTIONS,
                model=self._settings.model,
                tools=list(MERIDIAN_TOOLS),
                mcp_servers=mcp_servers,
            )
            sid_new = str(uuid.uuid4())
            ps = PlayerSession(session_id=sid_new, server_ids=list(server_ids), stack=stack, agent=agent)
            async with self._map_lock:
                self._sessions[sid_new] = ps
            return ps
        except Exception:
            await stack.aclose()
            raise

    async def close_session(self, session_id: str) -> None:
        async with self._map_lock:
            ps = self._sessions.pop(session_id, None)
        if ps is not None:
            await ps.stack.aclose()

    async def dispose_all(self) -> None:
        async with self._map_lock:
            items = list(self._sessions.values())
            self._sessions.clear()
        for ps in items:
            await ps.stack.aclose()

    async def chat(self, session_id: str, messages: list[dict[str, str]]) -> str:
        ps = self._sessions.get(session_id)
        if ps is None:
            raise KeyError("session_not_found")
        async with ps.lock:
            items: list[TResponseInputItem] = []
            for m in messages:
                role = m.get("role")
                content = (m.get("content") or "").strip()
                if role not in ("user", "assistant") or not content:
                    continue
                if role == "user":
                    items.append(_user_message_item(content))
                else:
                    items.append(_assistant_history_item(content))
            if not items:
                raise ValueError("No valid messages (need user/assistant with non-empty content).")
            last = items[-1]
            last_role = last.get("role") if isinstance(last, dict) else getattr(last, "role", None)
            if last_role != "user":
                raise ValueError("Conversation must end with a non-empty user message.")
            result = await Runner.run(ps.agent, items, max_turns=25)
            return (result.final_output or "").strip()
