import type { OrbState } from '../types/assistant';

interface VoiceStatusProps {
  state: OrbState;
  message?: string | null;
  recognizedText?: string | null;
  answerText?: string | null;
}

const STATE_LABELS: Record<OrbState, string> = {
  IDLE: 'Ready',
  LISTENING: 'Listening',
  PROCESSING: 'Thinking',
  SPEAKING: 'Speaking',
};

export function VoiceStatus({
  state,
  message,
  recognizedText,
  answerText,
}: VoiceStatusProps) {
  return (
    <div className="voice-status-wrap" aria-live="polite">
      {(recognizedText || answerText) && (
        <div className="conversation-panel">
          {recognizedText && (
            <p><span>You:</span> {recognizedText}</p>
          )}
          {answerText && (
            <p><span>Technex:</span> {answerText}</p>
          )}
        </div>
      )}
      <div className="voice-status">
        <span className={`status-dot status-dot--${state.toLowerCase()}`} />
        <span className="status-label">{message || STATE_LABELS[state]}</span>
      </div>
    </div>
  );
}
