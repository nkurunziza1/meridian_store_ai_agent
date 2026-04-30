import type { HTMLAttributes, ReactNode } from "react";

export interface HeadingProps extends HTMLAttributes<HTMLHeadingElement> {
  level?: 1 | 2 | 3;
  children: ReactNode;
}

export function Heading({ level = 2, children, style, ...rest }: HeadingProps) {
  const Tag = level === 1 ? "h1" : level === 2 ? "h2" : "h3";
  const fontSize = level === 1 ? "1.75rem" : level === 2 ? "1.25rem" : "1.05rem";
  return (
    <Tag
      style={{
        fontFamily: "var(--font-display)",
        fontWeight: 700,
        letterSpacing: "-0.02em",
        margin: 0,
        fontSize,
        color: "var(--text)",
        ...style,
      }}
      {...rest}
    >
      {children}
    </Tag>
  );
}
