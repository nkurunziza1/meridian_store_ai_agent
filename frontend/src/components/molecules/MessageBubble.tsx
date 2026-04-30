import type { ChatMessage } from "@/lib/types";
import { Heading } from "@/components/atoms/Heading";

export function MessageBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === "user";
  return (
    <div
      style={{
        alignSelf: isUser ? "flex-end" : "flex-start",
        maxWidth: "min(720px, 92%)",
        borderRadius: "var(--radius)",
        padding: "0.75rem 1rem",
        border: "1px solid var(--border)",
        background: isUser ? "#1e2a3a" : "var(--bg-elevated)",
        boxShadow: isUser ? "0 6px 24px #00000040" : "none",
      }}
    >
      <Heading level={3} style={{ fontSize: "0.7rem", color: "var(--muted)", marginBottom: "0.35rem" }}>
        {isUser ? "You" : "Agent"}
      </Heading>
      <div style={{ whiteSpace: "pre-wrap", fontSize: "0.95rem" }}>{message.content}</div>
    </div>
  );
}
