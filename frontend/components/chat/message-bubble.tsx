'use client';

import { cn } from '@/lib/utils';
import { Message } from '@/lib/types';
import { User, Music } from 'lucide-react';
import { motion } from 'framer-motion';
import { FeedbackButtons } from './feedback-buttons';

interface MessageBubbleProps {
  message: Message;
  isLatest?: boolean;
}

export function MessageBubble({ message, isLatest }: MessageBubbleProps) {
  const isUser = message.role === 'user';
  const showFeedback = !isUser && message.runId;

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, ease: 'easeOut' }}
      className={cn(
        "flex gap-3 max-w-3xl",
        isUser ? "ml-auto flex-row-reverse" : "mr-auto"
      )}
    >
      {/* Avatar */}
      <div
        className={cn(
          "flex-shrink-0 w-9 h-9 rounded-full flex items-center justify-center",
          isUser
            ? "bg-surface-800 text-surface-100"
            : "bg-gradient-to-br from-accent to-accent-light text-white shadow-md"
        )}
      >
        {isUser ? (
          <User size={18} strokeWidth={1.5} />
        ) : (
          <Music size={18} strokeWidth={1.5} />
        )}
      </div>

      {/* Message content */}
      <div
        className={cn(
          "flex flex-col gap-1",
          isUser ? "items-end" : "items-start"
        )}
      >
        <div
          className={cn(
            "px-4 py-3 rounded-2xl max-w-[520px]",
            isUser
              ? "bg-surface-800 text-surface-100 rounded-tr-md"
              : "bg-surface-100 text-ink shadow-sm border-l-4 border-l-accent rounded-tl-md"
          )}
        >
          <p className="text-[15px] leading-relaxed whitespace-pre-wrap">
            {message.content}
          </p>
        </div>

        {/* Timestamp and Feedback row */}
        <div className="flex items-center gap-2">
          <span className="text-[11px] text-ink-muted px-1">
            {formatTime(message.timestamp)}
          </span>
          {showFeedback && <FeedbackButtons runId={message.runId!} />}
        </div>
      </div>
    </motion.div>
  );
}

function formatTime(date: Date): string {
  return date.toLocaleTimeString('en-US', {
    hour: 'numeric',
    minute: '2-digit',
    hour12: true,
  });
}
