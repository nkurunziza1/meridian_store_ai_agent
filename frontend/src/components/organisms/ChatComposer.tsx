import { Button } from "@/components/atoms/Button";
import { TextArea } from "@/components/atoms/TextArea";
import { Heading } from "@/components/atoms/Heading";

export function ChatComposer({
  value,
  onChange,
  onSend,
  disabled,
  pending,
}: {
  value: string;
  onChange: (v: string) => void;
  onSend: () => void;
  disabled: boolean;
  pending: boolean;
}) {
  return (
    <section style={{ display: "flex", flexDirection: "column", gap: "0.5rem" }}>
      <Heading level={3}>Message</Heading>
      <TextArea
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder="e.g. Price for DeskLink USB-C hub, or ME-DK01…"
        disabled={disabled}
        onKeyDown={(e) => {
          if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            if (!disabled && !pending && value.trim()) onSend();
          }
        }}
      />
      <div style={{ display: "flex", justifyContent: "flex-end" }}>
        <Button variant="primary" onClick={onSend} disabled={disabled || pending || !value.trim()}>
          {pending ? "Sending…" : "Send"}
        </Button>
      </div>
    </section>
  );
}
