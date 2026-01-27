'use client';

import { useRef, useEffect } from 'react';
import { cn } from '@/lib/utils';
import { Message } from '@/lib/types';
import { MessageBubble } from './message-bubble';
import { Disc3 } from 'lucide-react';

interface MessageListProps {
  messages: Message[];
  isTyping?: boolean;
  className?: string;
  onPromptClick?: (prompt: string) => void;
}

export function MessageList({ messages, isTyping = false, className, onPromptClick }: MessageListProps) {
  const bottomRef = useRef<HTMLDivElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isTyping]);

  return (
    <div
      ref={containerRef}
      className={cn(
        "flex-1 overflow-y-auto px-6 py-6",
        className
      )}
    >
      {messages.length === 0 ? (
        <EmptyState onPromptClick={onPromptClick} />
      ) : (
        <div className="space-y-6 max-w-4xl mx-auto">
          {messages.map((message, index) => (
            <MessageBubble
              key={message.id}
              message={message}
              isLatest={index === messages.length - 1}
            />
          ))}

          {/* Typing indicator */}
          {isTyping && <TypingIndicator />}
        </div>
      )}
      <div ref={bottomRef} />
    </div>
  );
}

interface EmptyStateProps {
  onPromptClick?: (prompt: string) => void;
}

function EmptyState({ onPromptClick }: EmptyStateProps) {
  return (
    <div className="h-full flex flex-col items-center justify-center text-center px-4">
      {/* Decorative vinyl */}
      <div className="relative mb-8">
        <div className="w-32 h-32 rounded-full bg-gradient-to-br from-surface-800 to-surface-900 flex items-center justify-center shadow-xl">
          <div className="w-20 h-20 rounded-full bg-gradient-to-br from-surface-600 to-surface-700 flex items-center justify-center">
            <div className="w-8 h-8 rounded-full bg-accent shadow-inner" />
          </div>
          {/* Grooves */}
          <div className="absolute inset-4 rounded-full border border-surface-600/30" />
          <div className="absolute inset-8 rounded-full border border-surface-600/20" />
          <div className="absolute inset-12 rounded-full border border-surface-600/10" />
        </div>
        {/* Shine */}
        <div className="absolute top-4 right-4 w-16 h-8 bg-gradient-to-br from-white/20 to-transparent rounded-full blur-sm transform rotate-45" />
      </div>

      <h2 className="font-display text-3xl font-semibold text-ink mb-3">
        Welcome to Harmony
      </h2>
      <p className="text-ink-muted max-w-md mb-8 leading-relaxed text-base">
        I'm your personal music store assistant. I can help you discover songs,
        explore artists, and manage your account.
      </p>

      {/* Suggested prompts */}
      <div className="flex flex-wrap justify-center gap-3">
        {[
          "Find songs by The Beatles",
          "Show me albums by Led Zeppelin",
          "Look up customer #5"
        ].map((prompt) => (
          <button
            key={prompt}
            onClick={() => onPromptClick?.(prompt)}
            className={cn(
              "px-4 py-2.5 rounded-lg",
              "bg-transparent border-2 border-surface-300",
              "text-sm text-ink-light hover:text-ink",
              "hover:border-accent/50 hover:bg-surface-100",
              "transition-all duration-200"
            )}
          >
            {prompt}
          </button>
        ))}
      </div>
    </div>
  );
}

function TypingIndicator() {
  return (
    <div className="flex gap-3 max-w-3xl mr-auto">
      {/* Avatar */}
      <div className="flex-shrink-0 w-9 h-9 rounded-full bg-gradient-to-br from-accent to-accent-light flex items-center justify-center shadow-md">
        <Disc3 size={18} className="text-white animate-spin" style={{ animationDuration: '2s' }} />
      </div>

      {/* Typing dots */}
      <div className="px-4 py-3 rounded-2xl rounded-tl-md bg-surface-100 border-l-4 border-l-accent shadow-sm">
        <div className="flex items-center gap-1.5">
          {[0, 1, 2].map((i) => (
            <div
              key={i}
              className="w-2 h-2 rounded-full bg-ink-muted animate-pulse-soft"
              style={{ animationDelay: `${i * 0.2}s` }}
            />
          ))}
        </div>
      </div>
    </div>
  );
}
