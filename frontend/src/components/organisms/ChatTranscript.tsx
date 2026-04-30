import type { ChatMessage } from "@/lib/types";
import { MessageBubble } from "@/components/molecules/MessageBubble";
import { Heading } from "@/components/atoms/Heading";

export function ChatTranscript({ messages }: { messages: ChatMessage[] }) {
  return (
    <section
      style={{
        flex: 1,
        minHeight: "200px",
        maxHeight: "52vh",
        overflowY: "auto",
        border: "1px solid var(--border)",
        borderRadius: "12px",
        padding: "1rem",
        background: "#121820",
        display: "flex",
        flexDirection: "column",
        gap: "0.65rem",
      }}
    >
      <Heading level={2} style={{ marginBottom: "0.25rem" }}>
        Conversation
      </Heading>
      {messages.length === 0 ? (
        <p style={{ color: "var(--muted)", margin: 0 }}>
          Ask about Meridian Electronics products—catalog, prices, stock—or company details.
        </p>
      ) : (
        messages.map((m, i) => <MessageBubble key={`${m.role}-${i}`} message={m} />)
      )}
    </section>
  );
}
