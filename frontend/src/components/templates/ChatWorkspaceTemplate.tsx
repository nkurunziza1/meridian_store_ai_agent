import type { ReactNode } from "react";
import { Heading } from "@/components/atoms/Heading";

export function ChatWorkspaceTemplate({
  eyebrow,
  title,
  subtitle,
  chat,
  setup,
  tools,
}: {
  eyebrow: string;
  title: string;
  subtitle?: string | null;
  chat: ReactNode;
  setup?: ReactNode;
  tools?: ReactNode;
}) {
  const showSetup = setup != null || tools != null;
  return (
    <div
      style={{
        minHeight: "100%",
        display: "flex",
        flexDirection: "column",
        maxWidth: "720px",
        margin: "0 auto",
        padding: "1.5rem clamp(1rem, 3vw, 2rem) 2.5rem",
        gap: "1.25rem",
      }}
    >
      <header>
        <p
          style={{
            color: "var(--accent)",
            fontSize: "0.75rem",
            letterSpacing: "0.12em",
            margin: "0 0 0.35rem",
          }}
        >
          {eyebrow}
        </p>
        <Heading level={1} style={{ fontSize: "clamp(1.6rem, 4vw, 2.1rem)" }}>
          {title}
        </Heading>
        {subtitle ? (
          <p style={{ color: "var(--muted)", maxWidth: "52rem", margin: "0.35rem 0 0" }}>
            {subtitle}
          </p>
        ) : null}
      </header>
      {showSetup ? (
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "minmax(0, 1fr)",
            gap: "1.25rem",
          }}
        >
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))",
              gap: "1.25rem",
            }}
          >
            {setup}
            {tools != null ? (
              <aside
                style={{
                  border: "1px solid var(--border)",
                  borderRadius: "12px",
                  padding: "1rem 1.1rem",
                  background: "var(--bg-elevated)",
                }}
              >
                {tools}
              </aside>
            ) : null}
          </div>
        </div>
      ) : null}
      {chat}
    </div>
  );
}
