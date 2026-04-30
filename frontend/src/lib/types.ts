export type ChatRole = "user" | "assistant";

export interface ChatMessage {
  role: ChatRole;
  content: string;
}

export interface McpServerRow {
  id: string;
  label: string;
  description: string;
  tools?: McpToolPreview[];
}

export interface MeridianToolCard {
  name: string;
  description: string;
}

export interface McpToolPreview {
  name: string | null;
  description: string;
  input_schema: unknown;
}

export interface ServerToolsPreview {
  id: string;
  tools: McpToolPreview[];
}
