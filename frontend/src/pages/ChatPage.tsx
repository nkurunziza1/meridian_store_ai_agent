import { useCallback, useEffect, useRef, useState } from "react";
import {
  createSession,
  deleteSession,
  fetchAppCatalog,
  fetchHealth,
  sendChat,
  SessionNotFoundError,
} from "@/lib/api";
import type { ChatMessage, McpServerRow } from "@/lib/types";
import { ChatWorkspaceTemplate } from "@/components/templates/ChatWorkspaceTemplate";
import { ChatTranscript } from "@/components/organisms/ChatTranscript";
import { ChatComposer } from "@/components/organisms/ChatComposer";
import { Spinner } from "@/components/atoms/Spinner";

export function ChatPage() {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const serverIdsRef = useRef<string[]>([]);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [draft, setDraft] = useState("");
  const [error, setError] = useState<string | null>(null);

  const [bootPending, setBootPending] = useState(true);
  const [sendPending, setSendPending] = useState(false);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      setBootPending(true);
      setError(null);
      try {
        await fetchHealth();
        const c = await fetchAppCatalog(true);
        if (cancelled) return;
        const rows: McpServerRow[] = c.mcp_servers ?? [];
        const allIds = rows.map((s) => s.id);
        serverIdsRef.current = allIds;
        const res = await createSession(allIds);
        if (cancelled) {
          try {
            await deleteSession(res.session_id);
          } catch {
            /* ignore */
          }
          return;
        }
        setSessionId(res.session_id);
        setMessages([]);
        setDraft("");
      } catch (e) {
        if (!cancelled)
          setError(e instanceof Error ? e.message : "Could not connect. Is the API running?");
      } finally {
        if (!cancelled) setBootPending(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const onSend = useCallback(async () => {
    const text = draft.trim();
    if (!sessionId || !text) return;
    setSendPending(true);
    setError(null);
    const prior = messages;
    const nextThread: ChatMessage[] = [...prior, { role: "user", content: text }];
    setMessages(nextThread);
    setDraft("");
    try {
      let sid = sessionId;
      let reply: string;
      try {
        ({ reply } = await sendChat(sid, nextThread));
      } catch (e) {
        if (e instanceof SessionNotFoundError) {
          const res = await createSession(serverIdsRef.current);
          sid = res.session_id;
          setSessionId(sid);
          ({ reply } = await sendChat(sid, nextThread));
        } else {
          throw e;
        }
      }
      setMessages([...nextThread, { role: "assistant", content: reply }]);
    } catch (e) {
      setMessages(prior);
      setDraft(text);
      setError(e instanceof Error ? e.message : "Send failed.");
    } finally {
      setSendPending(false);
    }
  }, [draft, messages, sessionId]);

  return (
    <ChatWorkspaceTemplate eyebrow="Meridian Electronics" title="Assistant" chat={
        <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
          {bootPending ? (
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: "0.5rem",
                color: "var(--muted)",
              }}
            >
              <Spinner /> Connecting…
            </div>
          ) : null}
          {error ? (
            <div
              role="alert"
              style={{
                border: "1px solid var(--danger)",
                color: "var(--danger)",
                borderRadius: "var(--radius)",
                padding: "0.65rem 0.85rem",
                fontSize: "0.9rem",
              }}
            >
              {error}
            </div>
          ) : null}
          <ChatTranscript messages={messages} />
          <ChatComposer
            value={draft}
            onChange={setDraft}
            onSend={onSend}
            disabled={!sessionId || bootPending}
            pending={sendPending}
          />
        </div>
      }
    />
  );
}
