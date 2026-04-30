from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

_root = Path(__file__).resolve().parent.parent
_default_catalog_path = _root / "data" / "meridian_catalog.json"
_catalog_path: Path = _default_catalog_path
_cached: dict[str, Any] | None = None


def set_catalog_path(path: Path) -> None:
    global _cached, _catalog_path
    _catalog_path = path
    _cached = None


def _blob() -> dict[str, Any]:
    global _cached
    if _cached is None:
        _cached = json.loads(_catalog_path.read_text(encoding="utf-8"))
    return _cached


def company_block() -> dict[str, Any]:
    c = _blob().get("company")
    return dict(c) if isinstance(c, dict) else {}


def product_rows() -> list[dict[str, Any]]:
    raw = _blob().get("products")
    if not isinstance(raw, list):
        return []
    return [dict(p) for p in raw if isinstance(p, dict)]


def by_product_id(product_id: str) -> dict[str, Any] | None:
    pid = product_id.strip()
    if not pid:
        return None
    for p in product_rows():
        if str(p.get("id", "")).strip() == pid:
            return p
    return None


def by_sku(sku: str) -> dict[str, Any] | None:
    s = sku.strip()
    if not s:
        return None
    for p in product_rows():
        if str(p.get("sku", "")).strip().lower() == s.lower():
            return p
    return None


def _token_for_match(t: str) -> str:
    return re.sub(r"[^\w\-]+", "", t, flags=re.UNICODE).lower()


def resolve_product(lookup: str) -> dict[str, Any] | None:
    v = (lookup or "").strip()
    if not v:
        return None
    r = by_product_id(v) or by_sku(v)
    if r is not None:
        return r
    vn = re.sub(r"\s+", " ", v.lower()).strip()
    vn_flat = re.sub(r"[^\w]+", "", vn)
    best: dict[str, Any] | None = None
    best_len = 0
    for p in product_rows():
        name = str(p.get("name", "")).strip().lower()
        if not name:
            continue
        name_flat = re.sub(r"[^\w]+", "", name)
        if vn == name or vn in name or name in vn:
            return p
        if len(vn_flat) >= 4 and (vn_flat in name_flat or name_flat in vn_flat):
            if len(name) > best_len:
                best, best_len = p, len(name)
    if best is not None:
        return best
    hits = search_products(v, 5)
    if len(hits) == 1:
        return hits[0]
    return None


def search_products(query: str, limit: int) -> list[dict[str, Any]]:
    q = (query or "").strip().lower()
    if not q:
        return product_rows()[: max(1, min(limit, 50))]
    raw_tokens = [t for t in re.split(r"\s+", q) if t]
    tokens = [x for t in raw_tokens if (x := _token_for_match(t))]
    scored: list[tuple[int, dict[str, Any]]] = []
    for p in product_rows():
        hay = " ".join(
            str(p.get(k, ""))
            for k in ("id", "sku", "name", "category", "summary", "price_usd", "currency")
        ).lower()
        hay_tok = _token_for_match(hay.replace(" ", ""))
        score = 0
        for t in tokens:
            if len(t) < 2:
                continue
            if t in hay or t in hay_tok:
                score += 1
        if score:
            scored.append((score, p))
    scored.sort(key=lambda x: (-x[0], str(x[1].get("name", ""))))
    lim = max(1, min(int(limit), 50))
    return [p for _, p in scored[:lim]]


def price_for_product_id(product_id: str) -> dict[str, Any] | None:
    p = resolve_product(product_id)
    if p is None:
        return None
    return {
        "product_id": p.get("id"),
        "sku": p.get("sku"),
        "name": p.get("name"),
        "price_usd": p.get("price_usd"),
        "currency": p.get("currency"),
        "in_stock": p.get("in_stock"),
    }
