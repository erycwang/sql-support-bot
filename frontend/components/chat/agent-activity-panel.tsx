'use client';

import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { cn } from '@/lib/utils';
import { AgentActivity } from '@/lib/types';
import {
  ChevronDown,
  ChevronUp,
  Route,
  Wrench,
  MessageSquare,
  Sparkles
} from 'lucide-react';
import { Equalizer } from './equalizer';

interface AgentActivityPanelProps {
  activities: AgentActivity[];
  isProcessing: boolean;
  className?: string;
}

export function AgentActivityPanel({
  activities,
  isProcessing,
  className
}: AgentActivityPanelProps) {
  const [isExpanded, setIsExpanded] = useState(false);

  const getActivityIcon = (type: AgentActivity['type']) => {
    switch (type) {
      case 'routing':
        return <Route size={14} className="text-accent" />;
      case 'tool_call':
        return <Wrench size={14} className="text-amber-600" />;
      case 'response':
        return <MessageSquare size={14} className="text-emerald-600" />;
    }
  };

  const getAgentColor = (agent: string) => {
    switch (agent) {
      case 'general':
        return 'bg-violet-100 text-violet-700 border-violet-200';
      case 'music':
        return 'bg-rose-100 text-rose-700 border-rose-200';
      case 'customer':
        return 'bg-sky-100 text-sky-700 border-sky-200';
      case 'tools':
        return 'bg-amber-100 text-amber-700 border-amber-200';
      default:
        return 'bg-surface-100 text-ink-light border-surface-200';
    }
  };

  return (
    <div
      className={cn(
        "bg-white/60 backdrop-blur-sm border border-surface-200/80 rounded-xl overflow-hidden transition-all duration-300",
        isExpanded ? "shadow-lg" : "shadow-sm",
        className
      )}
    >
      {/* Header */}
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="w-full px-4 py-3 flex items-center justify-between hover:bg-surface-50/50 transition-colors"
      >
        <div className="flex items-center gap-3">
          <Sparkles size={16} className="text-accent" />
          <span className="text-sm font-medium text-ink">Agent Activity</span>
          {isProcessing && (
            <Equalizer isActive={true} className="ml-2" />
          )}
        </div>
        <div className="flex items-center gap-2">
          {activities.length > 0 && (
            <span className="text-xs text-ink-muted bg-surface-100 px-2 py-0.5 rounded-full">
              {activities.length} events
            </span>
          )}
          {isExpanded ? (
            <ChevronUp size={18} className="text-ink-muted" />
          ) : (
            <ChevronDown size={18} className="text-ink-muted" />
          )}
        </div>
      </button>

      {/* Content */}
      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.2 }}
            className="overflow-hidden"
          >
            <div className="px-4 pb-4 space-y-2 max-h-64 overflow-y-auto">
              {activities.length === 0 ? (
                <p className="text-sm text-ink-muted py-4 text-center">
                  No activity yet. Send a message to see the agents at work.
                </p>
              ) : (
                activities.map((activity, index) => (
                  <motion.div
                    key={activity.id}
                    initial={{ opacity: 0, x: -8 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.05 }}
                    className="flex items-start gap-3 py-2 border-b border-surface-100 last:border-0"
                  >
                    <div className="mt-0.5">
                      {getActivityIcon(activity.type)}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-1">
                        <span
                          className={cn(
                            "text-xs px-2 py-0.5 rounded-full border font-medium",
                            getAgentColor(activity.agent)
                          )}
                        >
                          {activity.agent}
                        </span>
                        <span className="text-[10px] text-ink-muted">
                          {formatTime(activity.timestamp)}
                        </span>
                      </div>
                      <p className="text-sm text-ink-light break-words">
                        {activity.content}
                      </p>
                    </div>
                  </motion.div>
                ))
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

function formatTime(date: Date): string {
  return date.toLocaleTimeString('en-US', {
    hour: 'numeric',
    minute: '2-digit',
    second: '2-digit',
    hour12: true,
  });
}
