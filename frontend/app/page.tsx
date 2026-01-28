'use client';

import { useState, useCallback } from 'react';
import { v4 as uuidv4 } from 'uuid';
import { Message, AgentActivity, StreamEvent } from '@/lib/types';
import { streamChat, resetChat } from '@/lib/api';
import { cn } from '@/lib/utils';
import {
  ChatHeader,
  ChatInput,
  MessageList,
  AgentActivityPanel
} from '@/components/chat';

export default function ChatPage() {
  const [sessionId] = useState(() => uuidv4());
  const [messages, setMessages] = useState<Message[]>([]);
  const [activities, setActivities] = useState<AgentActivity[]>([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const handleSend = useCallback(async (content: string) => {
    // Add user message
    const userMessage: Message = {
      id: uuidv4(),
      role: 'user',
      content,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMessage]);
    setIsProcessing(true);

    try {
      let assistantContent = '';
      let capturedRunId: string | undefined;

      for await (const event of streamChat(content, sessionId)) {
        // Process the streamed event
        const node = Object.keys(event)[0];
        const data = event[node as keyof typeof event] as { messages?: Array<{ content?: string; run_id?: string; tool_calls?: Array<{ name: string; args: Record<string, unknown> }> }> };

        if (data?.messages && data.messages.length > 0) {
          const lastMsg = data.messages[data.messages.length - 1];

          // Add activity for agent actions
          if (lastMsg.tool_calls && lastMsg.tool_calls.length > 0) {
            const toolCall = lastMsg.tool_calls[0];
            setActivities((prev) => [
              ...prev,
              {
                id: uuidv4(),
                agent: node,
                type: node === 'general' ? 'routing' : 'tool_call',
                content: node === 'general'
                  ? `Routing to ${(toolCall.args as { choice?: string }).choice || 'unknown'} agent`
                  : `Calling ${toolCall.name}(${JSON.stringify(toolCall.args)})`,
                timestamp: new Date(),
              },
            ]);
          } else if (lastMsg.content) {
            // Capture the assistant's final response
            const msgContent = lastMsg.content;
            assistantContent = msgContent;

            // Capture run_id from streamed message for feedback
            if (lastMsg.run_id) {
              capturedRunId = lastMsg.run_id;
            }

            // Add activity for response
            setActivities((prev) => [
              ...prev,
              {
                id: uuidv4(),
                agent: node,
                type: 'response',
                content: msgContent.substring(0, 100) + (msgContent.length > 100 ? '...' : ''),
                timestamp: new Date(),
              },
            ]);
          }
        }
      }

      // Add assistant message
      if (assistantContent) {
        const assistantMessage: Message = {
          id: uuidv4(),
          role: 'assistant',
          content: assistantContent,
          timestamp: new Date(),
          runId: capturedRunId,
        };
        setMessages((prev) => [...prev, assistantMessage]);
      }
    } catch (error) {
      console.error('Chat error:', error);
      // Add error message
      const errorMessage: Message = {
        id: uuidv4(),
        role: 'assistant',
        content: 'I apologize, but I encountered an error processing your request. Please try again.',
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsProcessing(false);
    }
  }, [sessionId]);

  const handleNewChat = useCallback(async () => {
    try {
      await resetChat(sessionId);
    } catch (error) {
      console.error('Reset error:', error);
    }
    setMessages([]);
    setActivities([]);
  }, [sessionId]);

  return (
    <div className="h-screen flex flex-col bg-gradient-to-br from-surface-50 via-surface-100 to-surface-50">
      {/* Noise texture overlay */}
      <div className="noise-overlay" />

      {/* Header */}
      <ChatHeader
        onNewChat={handleNewChat}
        onToggleSidebar={() => setSidebarOpen(!sidebarOpen)}
        isProcessing={isProcessing}
      />

      {/* Main content area */}
      <div className="flex-1 flex overflow-hidden">
        {/* Chat area */}
        <div className="flex-1 flex flex-col">
          <MessageList
            messages={messages}
            isTyping={isProcessing}
            onPromptClick={handleSend}
          />
          <ChatInput
            onSend={handleSend}
            disabled={isProcessing}
          />
        </div>

        {/* Side panel for agent activity - Desktop (always visible on lg+) */}
        <aside className="hidden lg:block w-80 border-l border-surface-200/50 bg-surface-50/50 p-4 overflow-y-auto">
          <AgentActivityPanel
            activities={activities}
            isProcessing={isProcessing}
          />

          {/* Additional info */}
          <div className="mt-6 p-4 bg-white/60 backdrop-blur-sm rounded-xl border border-surface-200/80">
            <h3 className="font-display text-sm text-ink mb-2">About This Demo</h3>
            <p className="text-xs text-ink-muted leading-relaxed">
              This chat interface connects to a multi-agent system powered by LangGraph.
              The agents specialize in music discovery and customer account management.
            </p>
            <div className="mt-3 pt-3 border-t border-surface-100">
              <p className="text-[10px] text-ink-muted/60 uppercase tracking-wide font-medium mb-2">
                Try asking about
              </p>
              <ul className="text-xs text-ink-light space-y-1">
                <li>• Songs by your favorite artist</li>
                <li>• Albums in our catalog</li>
                <li>• Customer account details</li>
              </ul>
            </div>
          </div>
        </aside>

        {/* Mobile sidebar overlay */}
        <div
          className={cn(
            "lg:hidden fixed inset-0 z-40 transition-opacity duration-300",
            sidebarOpen ? "opacity-100 pointer-events-auto" : "opacity-0 pointer-events-none"
          )}
        >
          {/* Backdrop */}
          <div
            className="absolute inset-0 bg-ink/20"
            onClick={() => setSidebarOpen(false)}
          />

          {/* Slide-in panel */}
          <aside
            className={cn(
              "absolute right-0 top-0 bottom-0 w-80 max-w-[85vw] bg-surface-50 border-l border-surface-200/50 p-4 overflow-y-auto",
              "transition-transform duration-300 ease-out",
              sidebarOpen ? "translate-x-0" : "translate-x-full"
            )}
          >
            <AgentActivityPanel
              activities={activities}
              isProcessing={isProcessing}
            />

            {/* Additional info */}
            <div className="mt-6 p-4 bg-white/60 backdrop-blur-sm rounded-xl border border-surface-200/80">
              <h3 className="font-display text-sm text-ink mb-2">About This Demo</h3>
              <p className="text-xs text-ink-muted leading-relaxed">
                This chat interface connects to a multi-agent system powered by LangGraph.
                The agents specialize in music discovery and customer account management.
              </p>
              <div className="mt-3 pt-3 border-t border-surface-100">
                <p className="text-[10px] text-ink-muted/60 uppercase tracking-wide font-medium mb-2">
                  Try asking about
                </p>
                <ul className="text-xs text-ink-light space-y-1">
                  <li>• Songs by your favorite artist</li>
                  <li>• Albums in our catalog</li>
                  <li>• Customer account details</li>
                </ul>
              </div>
            </div>
          </aside>
        </div>
      </div>
    </div>
  );
}
