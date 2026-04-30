# MCP chat stack (Week 2 + Week 6 pattern)

Minimal **FastAPI** backend plus **React (Vite + TypeScript)** frontend using **atomic design** (atoms → molecules → organisms → templates → pages).

## What it does

1. **Catalog** — `GET /api/mcp/servers` reads `mcp_servers.json` (add more stdio MCP definitions there). Use **`GET /api/mcp/servers?include_tools=true`** to run `list_tools` on **every** catalog server and attach a `tools` array to each row (the UI loads this on startup so you see the full tool list).
2. **Preview tools** — `POST /api/mcp/preview-tools` spins up **selected** servers briefly and returns each tool’s name/description/schema.
3. **Session** — `POST /api/sessions` starts long-lived stdio MCP subprocesses and an **OpenAI Agents SDK** `Agent` wired to those servers (same idea as `6_mcp/1_lab1.ipynb`).
4. **Chat** — `POST /api/sessions/{id}/messages` runs `Runner.run` with conversation history.

## Prerequisites

- Python **3.12+**, **uv**, **Node 20+** (or compatible).
- **`uvx`** on your `PATH`** (used to launch `mcp-server-fetch` by default).
- **API key** in environment (load from repo root `.env` when you start the API from this folder, or export manually):
  - **`OPENROUTER_API_KEY`** (recommended) and optionally `OPENROUTER_MODEL` (default `openai/gpt-4o-mini`), **or**
  - **`OPENAI_API_KEY`** and optionally `OPENAI_MODEL` (default `gpt-4o-mini`).

**Tracing:** the OpenAI Agents SDK can export traces to **platform.openai.com** using `OPENAI_API_KEY`. With **OpenRouter only**, that often produces a **401** log (“Tracing client error”). This app calls **`set_tracing_disabled(True)`** when the model provider is OpenRouter. To turn tracing off for any setup, set **`OPENAI_AGENTS_DISABLE_TRACING=true`** in the environment (see the SDK’s `DefaultTraceProvider`).

## Run locally

**Terminal A — backend** (from this directory):

```bash
cd 2_openai/mcp_chat_stack
uv sync
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

`app/settings.py` loads **`../../.env`** from the bootcamp repo root (`agents/.env`) when present, so you usually do not need to `export` keys manually.

**Terminal B — frontend**:

```bash
cd 2_openai/mcp_chat_stack/frontend
npm install
npm run dev
```

Open **http://localhost:5173**. The Vite dev server proxies `/api` to `http://127.0.0.1:8000`.

## Later deployment (your plan)

- **Backend:** Docker → **ECR** → **App Runner** (or ECS): run `uvicorn` with the same env vars; ensure `uvx` / MCP commands are available in the image or switch to HTTP MCP.
- **Frontend:** `npm run build` → static `dist/` → **S3 + CloudFront**; set `VITE_API_URL` to your public API origin if the app is not served on the same host (otherwise leave unset and use same-origin `/api`).

## Project layout

**Note:** `mcp-server-fetch` normally exposes **one** tool named `fetch`. To see **more** tools in the inventory, add more entries to `mcp_servers.json` (each stdio server contributes its own tool list).

```
mcp_chat_stack/
  app/                 # FastAPI + session manager + OpenAI Agents + MCP
  mcp_servers.json     # Editable MCP server catalog (stdio)
  frontend/src/
    components/
      atoms/
      molecules/
      organisms/
      templates/
    pages/
    lib/
```
