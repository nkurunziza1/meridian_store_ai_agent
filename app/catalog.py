from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class McpServerSpec:
    id: str
    label: str
    description: str
    command: str
    args: list[str]


@dataclass(frozen=True)
class McpCatalog:
    servers: tuple[McpServerSpec, ...]


def _default_config_path() -> Path:
    return Path(__file__).resolve().parent.parent / "mcp_servers.json"


def load_catalog(path: Path | None = None) -> McpCatalog:
    p = path or _default_config_path()
    raw = json.loads(p.read_text(encoding="utf-8"))
    servers_raw = raw.get("servers") or []
    servers: list[McpServerSpec] = []
    for item in servers_raw:
        servers.append(
            McpServerSpec(
                id=str(item["id"]),
                label=str(item.get("label") or item["id"]),
                description=str(item.get("description") or ""),
                command=str(item["command"]),
                args=[str(a) for a in (item.get("args") or [])],
            )
        )
    return McpCatalog(servers=tuple(servers))


def catalog_public_rows(catalog: McpCatalog) -> list[dict[str, Any]]:
    return [
        {"id": s.id, "label": s.label, "description": s.description}
        for s in catalog.servers
    ]
