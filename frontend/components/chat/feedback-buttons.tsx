'use client';

import { useState } from 'react';
import { ThumbsUp, ThumbsDown } from 'lucide-react';
import { cn } from '@/lib/utils';
import { submitFeedback } from '@/lib/api';

interface FeedbackButtonsProps {
  runId: string;
}

export function FeedbackButtons({ runId }: FeedbackButtonsProps) {
  const [feedback, setFeedback] = useState<number | null>(null);
  const [comment, setComment] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [showComment, setShowComment] = useState(false);

  const handleFeedback = async (score: number) => {
    if (feedback !== null || isSubmitting) return;

    setFeedback(score);
    setIsSubmitting(true);

    try {
      await submitFeedback(runId, score);
      // Show comment input after feedback
      setShowComment(true);
    } catch (error) {
      console.error('Failed to submit feedback:', error);
      setFeedback(null);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleCommentSubmit = async () => {
    if (!comment.trim() || feedback === null) return;

    setIsSubmitting(true);
    try {
      await submitFeedback(runId, feedback, comment);
      setShowComment(false);
      setComment('');
    } catch (error) {
      console.error('Failed to submit comment:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="flex items-center gap-2 mt-1">
      <button
        onClick={() => handleFeedback(1)}
        disabled={feedback !== null || isSubmitting}
        className={cn(
          "p-1.5 rounded-md transition-colors",
          feedback === 1
            ? "bg-green-100 text-green-600"
            : "hover:bg-surface-100 text-ink-muted hover:text-ink-light",
          feedback !== null && feedback !== 1 && "opacity-40"
        )}
        title="Helpful"
      >
        <ThumbsUp size={14} />
      </button>

      <button
        onClick={() => handleFeedback(0)}
        disabled={feedback !== null || isSubmitting}
        className={cn(
          "p-1.5 rounded-md transition-colors",
          feedback === 0
            ? "bg-red-100 text-red-600"
            : "hover:bg-surface-100 text-ink-muted hover:text-ink-light",
          feedback !== null && feedback !== 0 && "opacity-40"
        )}
        title="Not helpful"
      >
        <ThumbsDown size={14} />
      </button>

      {showComment && (
        <div className="flex items-center gap-2 ml-2">
          <input
            type="text"
            value={comment}
            onChange={(e) => setComment(e.target.value)}
            placeholder="Add a comment (optional)"
            className="text-xs px-2 py-1 rounded border border-surface-200 bg-white focus:outline-none focus:border-accent w-48"
            onKeyDown={(e) => e.key === 'Enter' && handleCommentSubmit()}
          />
          <button
            onClick={handleCommentSubmit}
            disabled={isSubmitting || !comment.trim()}
            className="text-xs text-accent hover:underline disabled:opacity-50"
          >
            Send
          </button>
          <button
            onClick={() => setShowComment(false)}
            className="text-xs text-ink-muted hover:text-ink-light"
          >
            Skip
          </button>
        </div>
      )}
    </div>
  );
}
