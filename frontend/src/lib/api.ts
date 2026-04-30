import type {
  ChatMessage,
  MeridianToolCard,
  McpServerRow,
  ServerToolsPreview,
} from "./types";

const prefix = () => import.meta.env.VITE_API_URL ?? "";

async function parseJson<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || res.statusText);
  }
  return res.json() as Promise<T>;
}

export async function fetchHealth(): Promise<{ status: string; provider: string }> {
  const res = await fetch(`${prefix()}/api/health`);
  return parseJson(res);
}

export async function fetchAppCatalog(includeTools = false): Promise<{
  mcp_servers: McpServerRow[];
  meridian_tools: MeridianToolCard[];
}> {
  const q = includeTools ? "?include_tools=true" : "";
  const res = await fetch(`${prefix()}/api/catalog${q}`);
  return parseJson(res);
}

export async function previewMcpTools(
  serverIds: string[],
): Promise<{ servers: ServerToolsPreview[] }> {
  const res = await fetch(`${prefix()}/api/mcp/preview-tools`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ server_ids: serverIds }),
  });
  return parseJson(res);
}

export async function createSession(
  serverIds: string[],
): Promise<{ session_id: string; server_ids: string[] }> {
  const res = await fetch(`${prefix()}/api/sessions`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ server_ids: serverIds }),
  });
  return parseJson(res);
}

export class SessionNotFoundError extends Error {
  readonly code = "SESSION_NOT_FOUND" as const;
  constructor() {
    super("Session not found or expired.");
    this.name = "SessionNotFoundError";
  }
}

export async function sendChat(
  sessionId: string,
  messages: ChatMessage[],
): Promise<{ reply: string }> {
  const payload = {
    messages: messages.map((m) => ({ role: m.role, content: m.content })),
  };
  const res = await fetch(`${prefix()}/api/sessions/${sessionId}/messages`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (res.status === 404) {
    throw new SessionNotFoundError();
  }
  return parseJson(res);
}

export async function deleteSession(sessionId: string): Promise<void> {
  const res = await fetch(`${prefix()}/api/sessions/${sessionId}`, { method: "DELETE" });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || res.statusText);
  }
}
