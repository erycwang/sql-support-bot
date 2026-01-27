'use client';

import { cn } from '@/lib/utils';

interface EqualizerProps {
  isActive: boolean;
  className?: string;
}

export function Equalizer({ isActive, className }: EqualizerProps) {
  return (
    <div
      className={cn(
        "flex items-end gap-[3px] h-5",
        !isActive && "opacity-30",
        className
      )}
    >
      {[...Array(5)].map((_, i) => (
        <div
          key={i}
          className={cn(
            "w-[3px] rounded-full transition-all duration-300",
            isActive
              ? "bg-gradient-to-t from-accent to-accent-light eq-bar"
              : "bg-surface-400 h-1"
          )}
          style={{
            animationDelay: isActive ? `${i * 0.1}s` : '0s',
            animationPlayState: isActive ? 'running' : 'paused',
          }}
        />
      ))}
    </div>
  );
}
