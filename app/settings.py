from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from openai import AsyncOpenAI

from agents import OpenAIChatCompletionsModel


def _package_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _load_env_files() -> None:
    here = Path(__file__).resolve()
    stack_root = here.parents[1]
    repo_root = here.parents[3]
    for p in (repo_root / ".env", stack_root / ".env", Path.cwd() / ".env"):
        if p.is_file():
            load_dotenv(p, override=True)


def _resolve_optional_path(env_name: str, default: Path) -> Path:
    raw = os.getenv(env_name, "").strip()
    if not raw:
        return default
    p = Path(raw)
    if p.is_absolute():
        return p
    return (_package_root() / p).resolve()


@dataclass(frozen=True)
class Settings:
    provider: str
    model: OpenAIChatCompletionsModel | str
    meridian_catalog_path: Path
    mcp_servers_json_path: Path

    @staticmethod
    def load() -> "Settings":
        _load_env_files()
        root = _package_root()
        meridian_catalog = _resolve_optional_path(
            "MERIDIAN_CATALOG_JSON",
            root / "data" / "meridian_catalog.json",
        )
        mcp_servers = _resolve_optional_path(
            "MCP_SERVERS_JSON",
            root / "mcp_servers.json",
        )
        or_key = os.getenv("OPENROUTER_API_KEY", "").strip()
        oa_key = os.getenv("OPENAI_API_KEY", "").strip()
        if or_key:
            client = AsyncOpenAI(
                base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1").strip(),
                api_key=or_key,
            )
            mid = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini").strip()
            return Settings(
                provider="openrouter",
                model=OpenAIChatCompletionsModel(model=mid, openai_client=client),
                meridian_catalog_path=meridian_catalog,
                mcp_servers_json_path=mcp_servers,
            )
        if oa_key:
            return Settings(
                provider="openai",
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip(),
                meridian_catalog_path=meridian_catalog,
                mcp_servers_json_path=mcp_servers,
            )
        raise RuntimeError(
            "Set OPENROUTER_API_KEY or OPENAI_API_KEY in the environment (e.g. .env in repo root or mcp_chat_stack)."
        )
