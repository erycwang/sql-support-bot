'use client';

import { cn } from '@/lib/utils';
import { Music2, Plus, PanelRight } from 'lucide-react';
import { Equalizer } from './equalizer';

interface ChatHeaderProps {
  onNewChat: () => void;
  onToggleSidebar?: () => void;
  isProcessing?: boolean;
  className?: string;
}

export function ChatHeader({ onNewChat, onToggleSidebar, isProcessing = false, className }: ChatHeaderProps) {
  return (
    <header
      className={cn(
        "flex items-center justify-between px-6 py-4 bg-white/40 backdrop-blur-md border-b border-surface-200/50",
        className
      )}
    >
      {/* Logo / Brand */}
      <div className="flex items-center gap-3">
        <div className="relative">
          <div className="w-10 h-10 rounded-full bg-gradient-to-br from-accent to-accent-light flex items-center justify-center shadow-md">
            <Music2 size={20} className="text-white" strokeWidth={1.5} />
          </div>
          {/* Vinyl record ring */}
          <div className="absolute inset-0 rounded-full border-2 border-surface-900/10 scale-125 opacity-50" />
        </div>
        <div>
          <h1 className="font-display text-lg text-ink tracking-tight">
            Harmony
          </h1>
          <p className="text-[11px] text-ink-muted -mt-0.5">Music Store Support</p>
        </div>
        {isProcessing && (
          <Equalizer isActive={true} className="ml-3" />
        )}
      </div>

      {/* Actions */}
      <div className="flex items-center gap-2">
        <button
          onClick={onNewChat}
          className={cn(
            "flex items-center gap-2 px-4 py-2 rounded-lg",
            "bg-transparent border-2 border-accent text-accent",
            "hover:bg-accent hover:text-white active:bg-accent-dark",
            "transition-colors duration-150",
            "focus:outline-none focus-visible:ring-2 focus-visible:ring-accent focus-visible:ring-offset-2",
            "text-sm font-medium"
          )}
        >
          <Plus size={16} strokeWidth={2} />
          <span>New Chat</span>
        </button>

        {/* Sidebar toggle - visible only on small screens */}
        {onToggleSidebar && (
          <button
            onClick={onToggleSidebar}
            className={cn(
              "lg:hidden flex items-center justify-center p-2 rounded-lg",
              "bg-transparent border-2 border-surface-300 text-ink-muted",
              "hover:border-accent hover:text-accent",
              "transition-colors duration-150",
              "focus:outline-none focus-visible:ring-2 focus-visible:ring-accent focus-visible:ring-offset-2"
            )}
            aria-label="Toggle activity panel"
          >
            <PanelRight size={20} strokeWidth={1.5} />
          </button>
        )}
      </div>
    </header>
  );
}
