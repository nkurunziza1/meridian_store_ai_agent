import type { McpServerRow } from "@/lib/types";

export function ServerToggleRow({
  server,
  checked,
  onChange,
}: {
  server: McpServerRow;
  checked: boolean;
  onChange: (id: string, next: boolean) => void;
}) {
  return (
    <label
      style={{
        display: "flex",
        gap: "0.75rem",
        alignItems: "flex-start",
        padding: "0.65rem 0.75rem",
        borderRadius: "var(--radius)",
        border: `1px solid ${checked ? "var(--accent)" : "var(--border)"}`,
        background: checked ? "#1a2230" : "transparent",
        cursor: "pointer",
      }}
    >
      <input
        type="checkbox"
        checked={checked}
        onChange={(e) => onChange(server.id, e.target.checked)}
        style={{ marginTop: "0.2rem" }}
      />
      <span>
        <strong style={{ display: "block", fontSize: "0.95rem" }}>{server.label}</strong>
        <span style={{ color: "var(--muted)", fontSize: "0.85rem" }}>{server.description}</span>
      </span>
    </label>
  );
}
