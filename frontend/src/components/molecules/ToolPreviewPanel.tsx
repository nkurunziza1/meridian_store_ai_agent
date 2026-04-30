import type { MeridianToolCard, ServerToolsPreview } from "@/lib/types";
import { Heading } from "@/components/atoms/Heading";
import { Spinner } from "@/components/atoms/Spinner";

export function ToolPreviewPanel({
  catalogLoading,
  meridianTools,
  mcpBlocks,
}: {
  catalogLoading: boolean;
  meridianTools: MeridianToolCard[];
  mcpBlocks: ServerToolsPreview[] | null;
}) {
  if (catalogLoading) {
    return (
      <div style={{ display: "flex", alignItems: "center", gap: "0.5rem", color: "var(--muted)" }}>
        <Spinner /> Loading…
      </div>
    );
  }
  const m = meridianTools;
  const b = mcpBlocks ?? [];
  const mcpTotal = b.reduce((n, x) => n + x.tools.length, 0);
  if (m.length === 0 && b.length === 0) {
    return (
      <p style={{ color: "var(--muted)", fontSize: "0.9rem", margin: 0 }}>
        No MCP servers in the catalog. Meridian built-in tools still run in every session.
      </p>
    );
  }
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
      {m.length > 0 ? (
        <section>
          <Heading level={3} style={{ marginBottom: "0.5rem" }}>
            Meridian Electronics ({m.length})
          </Heading>
          <p style={{ margin: "0 0 0.5rem", fontSize: "0.8rem", color: "var(--muted)" }}>
            Catalog-backed tools: product lookup, search, pricing, company facts.
          </p>
          <ul style={{ margin: 0, paddingLeft: "1.1rem", color: "var(--muted)" }}>
            {m.map((t) => (
              <li key={t.name} style={{ marginBottom: "0.35rem" }}>
                <strong style={{ color: "var(--text)" }}>{t.name}</strong>
                {t.description ? ` — ${t.description}` : null}
              </li>
            ))}
          </ul>
        </section>
      ) : null}
      {b.length > 0 ? (
        <>
          <p style={{ margin: 0, fontSize: "0.8rem", color: "var(--muted)" }}>
            Optional MCP: {mcpTotal} tool{mcpTotal === 1 ? "" : "s"} across {b.length} server
            {b.length === 1 ? "" : "s"}.
          </p>
          {b.map((block) => (
            <section key={block.id}>
              <Heading level={3} style={{ marginBottom: "0.5rem" }}>
                {block.id} ({block.tools.length})
              </Heading>
              <ul style={{ margin: 0, paddingLeft: "1.1rem", color: "var(--muted)" }}>
                {block.tools.map((t, idx) => (
                  <li
                    key={`${block.id}-${t.name ?? "tool"}-${idx}`}
                    style={{ marginBottom: "0.35rem" }}
                  >
                    <strong style={{ color: "var(--text)" }}>{t.name}</strong>
                    {t.description ? ` — ${t.description}` : null}
                  </li>
                ))}
              </ul>
            </section>
          ))}
        </>
      ) : null}
    </div>
  );
}
