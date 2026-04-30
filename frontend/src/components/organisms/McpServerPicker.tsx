import type { McpServerRow } from "@/lib/types";
import { Heading } from "@/components/atoms/Heading";
import { Button } from "@/components/atoms/Button";
import { ServerToggleRow } from "@/components/molecules/ServerToggleRow";

export function McpServerPicker({
  title,
  servers,
  selected,
  onToggle,
  onDiscover,
  onStart,
  discoverPending,
  startPending,
  disabledStart,
}: {
  title: string;
  servers: McpServerRow[];
  selected: Set<string>;
  onToggle: (id: string, next: boolean) => void;
  onDiscover: () => void;
  onStart: () => void;
  discoverPending: boolean;
  startPending: boolean;
  disabledStart: boolean;
}) {
  return (
    <section
      style={{
        border: "1px solid var(--border)",
        borderRadius: "12px",
        padding: "1rem 1.1rem",
        background: "var(--bg-elevated)",
      }}
    >
      <Heading level={2} style={{ marginBottom: "0.75rem" }}>
        {title}
      </Heading>
      <div style={{ display: "flex", flexDirection: "column", gap: "0.5rem", marginBottom: "1rem" }}>
        {servers.map((s) => (
          <ServerToggleRow
            key={s.id}
            server={s}
            checked={selected.has(s.id)}
            onChange={onToggle}
          />
        ))}
      </div>
      <div style={{ display: "flex", flexWrap: "wrap", gap: "0.5rem" }}>
        <Button variant="ghost" onClick={onDiscover} disabled={discoverPending || selected.size === 0}>
          {discoverPending ? "Discovering…" : "Discover tools"}
        </Button>
        <Button variant="primary" onClick={onStart} disabled={startPending || disabledStart}>
          {startPending ? "Starting…" : "Start session"}
        </Button>
      </div>
    </section>
  );
}
