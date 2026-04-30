import type { TextareaHTMLAttributes } from "react";

export type TextAreaProps = TextareaHTMLAttributes<HTMLTextAreaElement>;

export function TextArea({ style, ...rest }: TextAreaProps) {
  return (
    <textarea
      style={{
        width: "100%",
        minHeight: "88px",
        resize: "vertical",
        borderRadius: "var(--radius)",
        border: "1px solid var(--border)",
        background: "var(--bg-elevated)",
        color: "var(--text)",
        padding: "0.75rem 0.9rem",
        fontFamily: "var(--font-sans)",
        fontSize: "0.95rem",
        outline: "none",
        ...style,
      }}
      {...rest}
    />
  );
}
