export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  runId?: string;  // LangSmith run_id for feedback
}

export interface AgentActivity {
  id: string;
  agent: string;
  type: 'routing' | 'tool_call' | 'response';
  content: string;
  timestamp: Date;
}

export interface ToolCall {
  name: string;
  args: Record<string, unknown>;
}

export interface StreamEvent {
  node: string;
  content?: string;
  tool_calls?: ToolCall[];
  done?: boolean;
}
