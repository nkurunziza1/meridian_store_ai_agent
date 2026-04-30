from __future__ import annotations

import json
from typing import Any

from agents import function_tool

from . import meridian_store as store

MERIDIAN_INSTRUCTIONS = (
    "You are the Meridian Electronics assistant. "
    "Only answer questions about Meridian Electronics products in this catalog (specs, prices, availability), "
    "plus company information returned by company_snapshot. "
    "When the user greets you or the thread is empty of product detail, open with a short line that names "
    "Meridian Electronics products and our catalog explicitly—do not use a vague line like only "
    "\"Meridian\" or \"Meridian Electronics today\" without saying products. "
    "Example tone: offer help with our electronics products, pricing, and stock, and company facts from our records. "
    "If the user asks about anything else (general knowledge, other brands, coding, politics, etc.), "
    "say clearly that you only help with Meridian Electronics products and company information, and do not answer the unrelated topic. "
    "Use Meridian tools before stating catalog, price, stock, or company facts. "
    "Pass the user's product phrase into fetch_product, search_products, or product_price as given "
    "(SKU, ME- id, or natural name); tools resolve names and ignore stray punctuation. "
    "If fetch_product or product_price returns found true with in_stock true, give the real price and confirm it is in stock—never say it is unavailable. "
    "If fetch_product or product_price returns found false, or search_products returns count 0, tell the customer "
    "that the item is not in our current offering, is not available right now, and that we will contact them when it becomes available. "
    "Do not invent products, prices, or specs. "
    "If a product is in the catalog with in_stock false, say it is not in stock at the moment and we will reach out when it is available again. "
    "Keep replies concise unless the user asks for more detail."
)


@function_tool
async def fetch_product(lookup: str) -> str:
    v = (lookup or "").strip()
    if not v:
        return json.dumps({"found": False, "reason": "empty_lookup"})
    row = store.resolve_product(v)
    if row is None:
        return json.dumps({"found": False, "reason": "not_in_catalog"})
    return json.dumps({"found": True, "product": row})


@function_tool
async def search_products(query: str, limit: int = 8) -> str:
    rows = store.search_products(query, limit)
    slim = [
        {
            "id": r.get("id"),
            "sku": r.get("sku"),
            "name": r.get("name"),
            "category": r.get("category"),
            "price_usd": r.get("price_usd"),
            "currency": r.get("currency"),
            "in_stock": r.get("in_stock"),
        }
        for r in rows
    ]
    return json.dumps({"count": len(slim), "products": slim, "none_match": len(slim) == 0})


@function_tool
async def product_price(product_id: str) -> str:
    p = store.price_for_product_id(product_id)
    if p is None:
        return json.dumps({"found": False, "reason": "not_in_catalog"})
    return json.dumps({"found": True, "price": p})


@function_tool
async def company_snapshot() -> str:
    return json.dumps(store.company_block())


MERIDIAN_TOOLS = [
    fetch_product,
    search_products,
    product_price,
    company_snapshot,
]


def meridian_tool_cards() -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    for t in MERIDIAN_TOOLS:
        out.append({"name": t.name, "description": t.description or ""})
    return out
