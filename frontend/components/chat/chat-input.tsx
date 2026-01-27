'use client';

import { useState, useRef, useEffect, KeyboardEvent } from 'react';
import { cn } from '@/lib/utils';
import { Send, Loader2 } from 'lucide-react';

interface ChatInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
  placeholder?: string;
}

export function ChatInput({
  onSend,
  disabled = false,
  placeholder = "Ask about music or your account..."
}: ChatInputProps) {
  const [value, setValue] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const prevDisabledRef = useRef(disabled);

  // Refocus textarea when transitioning from disabled to enabled
  useEffect(() => {
    if (prevDisabledRef.current && !disabled) {
      textareaRef.current?.focus();
    }
    prevDisabledRef.current = disabled;
  }, [disabled]);

  // Auto-resize textarea
  useEffect(() => {
    const textarea = textareaRef.current;
    if (textarea) {
      textarea.style.height = 'auto';
      textarea.style.height = `${Math.min(textarea.scrollHeight, 160)}px`;
    }
  }, [value]);

  const handleSubmit = () => {
    const trimmed = value.trim();
    if (trimmed && !disabled) {
      onSend(trimmed);
      setValue('');
    }
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className="relative">
      {/* Decorative gradient line */}
      <div className="absolute -top-px left-4 right-4 h-px bg-gradient-to-r from-transparent via-accent/30 to-transparent" />

      <div className="p-4">
        <div
          className={cn(
            "flex items-end gap-3 bg-surface-50 rounded-2xl border-2 transition-all duration-200",
            "shadow-sm hover:shadow-md focus-within:shadow-md",
            disabled
              ? "border-surface-300 opacity-70"
              : "border-surface-300 focus-within:border-accent"
          )}
        >
          <textarea
            ref={textareaRef}
            value={value}
            onChange={(e) => setValue(e.target.value)}
            onKeyDown={handleKeyDown}
            disabled={disabled}
            placeholder={placeholder}
            rows={1}
            className={cn(
              "flex-1 py-3.5 pl-4 pr-2 bg-transparent resize-none",
              "text-[15px] text-ink placeholder:text-ink-muted/60",
              "focus:outline-none",
              "disabled:cursor-not-allowed"
            )}
          />

          <button
            onClick={handleSubmit}
            disabled={disabled || !value.trim()}
            className={cn(
              "flex-shrink-0 p-2.5 m-1.5 rounded-xl transition-all duration-200",
              "focus:outline-none focus-visible:ring-2 focus-visible:ring-accent focus-visible:ring-offset-2",
              value.trim() && !disabled
                ? "bg-gradient-to-br from-accent to-accent-light text-white shadow-md hover:shadow-lg hover:scale-105 active:scale-95"
                : "bg-surface-100 text-ink-muted cursor-not-allowed"
            )}
            aria-label="Send message"
          >
            {disabled ? (
              <Loader2 size={20} className="animate-spin" />
            ) : (
              <Send size={20} strokeWidth={1.5} />
            )}
          </button>
        </div>

        <p className="text-[11px] text-ink-muted/60 mt-2 text-center">
          Press <kbd className="px-1.5 py-0.5 bg-surface-100 rounded text-[10px] font-mono">Enter</kbd> to send
          · <kbd className="px-1.5 py-0.5 bg-surface-100 rounded text-[10px] font-mono">Shift+Enter</kbd> for new line
        </p>
      </div>
    </div>
  );
}
