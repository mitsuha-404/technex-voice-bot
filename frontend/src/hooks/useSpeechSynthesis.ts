import { useCallback, useEffect, useRef } from 'react';

interface SpeakOptions {
  onStart?: () => void;
  onBoundary?: () => void;
  onEnd?: () => void;
  onError?: () => void;
}

interface UseSpeechSynthesisResult {
  isSupported: boolean;
  speak: (text: string, lang: 'en' | 'hi', options?: SpeakOptions) => void;
  cancel: () => void;
  unlock: () => void;
}

function pickVoice(lang: 'en' | 'hi'): SpeechSynthesisVoice | null {
  if (typeof window === 'undefined' || !('speechSynthesis' in window)) return null;
  const voices = window.speechSynthesis.getVoices();
  if (!voices.length) return null;

  const preferredPrefix = lang === 'hi' ? 'hi' : 'en-in';
  const fallbackPrefix = lang === 'hi' ? 'hi' : 'en';

  return (
    voices.find((v) => v.lang.toLowerCase().startsWith(preferredPrefix)) ||
    voices.find((v) => v.lang.toLowerCase().startsWith(fallbackPrefix)) ||
    null
  );
}

/**
 * Browser speechSynthesis wrapper for English and Hindi voice output.
 * Includes completion and start-stall watchdogs so the assistant never gets stuck in SPEAKING.
 */
export function useSpeechSynthesis(): UseSpeechSynthesisResult {
  const isSupported = typeof window !== 'undefined' && 'speechSynthesis' in window;
  const utteranceRef = useRef<SpeechSynthesisUtterance | null>(null);
  const startWatchdogRef = useRef<number | null>(null);
  const endWatchdogRef = useRef<number | null>(null);
  const pollTimerRef = useRef<number | null>(null);

  const clearWatchdogs = useCallback(() => {
    if (startWatchdogRef.current !== null) {
      window.clearTimeout(startWatchdogRef.current);
      startWatchdogRef.current = null;
    }
    if (endWatchdogRef.current !== null) {
      window.clearTimeout(endWatchdogRef.current);
      endWatchdogRef.current = null;
    }
    if (pollTimerRef.current !== null) {
      window.clearInterval(pollTimerRef.current);
      pollTimerRef.current = null;
    }
  }, []);

  useEffect(() => {
    if (!isSupported) return;
    const loadVoices = () => {
      window.speechSynthesis.getVoices();
    };
    loadVoices();
    window.speechSynthesis.addEventListener('voiceschanged', loadVoices);
    return () => {
      clearWatchdogs();
      window.speechSynthesis.removeEventListener('voiceschanged', loadVoices);
      window.speechSynthesis.cancel();
    };
  }, [isSupported, clearWatchdogs]);

  const unlock = useCallback(() => {
    if (!isSupported) return;
    const silent = new SpeechSynthesisUtterance('');
    silent.volume = 0;
    window.speechSynthesis.speak(silent);
  }, [isSupported]);

  const cancel = useCallback(() => {
    if (!isSupported) return;
    clearWatchdogs();
    utteranceRef.current = null;
    window.speechSynthesis.cancel();
  }, [isSupported, clearWatchdogs]);

  const speak = useCallback(
    (text: string, lang: 'en' | 'hi', options?: SpeakOptions) => {
      if (!isSupported || !text.trim()) {
        options?.onError?.();
        return;
      }

      clearWatchdogs();
      window.speechSynthesis.cancel();

      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = lang === 'hi' ? 'hi-IN' : 'en-IN';
      utterance.rate = 1.0;

      const voice = pickVoice(lang);
      if (voice) {
        utterance.voice = voice;
      }

      let finished = false;
      let started = false;

      const finish = (isError: boolean) => {
        if (finished) return;
        finished = true;
        clearWatchdogs();
        utteranceRef.current = null;
        if (isError) {
          options?.onError?.();
        } else {
          options?.onEnd?.();
        }
      };

      utterance.onstart = () => {
        if (finished) return;
        started = true;
        if (startWatchdogRef.current !== null) {
          window.clearTimeout(startWatchdogRef.current);
          startWatchdogRef.current = null;
        }
        options?.onStart?.();

        // Chrome/Edge occasionally drop onend on long utterances; poll speaking state as a safety net.
        pollTimerRef.current = window.setInterval(() => {
          if (finished) return;
          if (!window.speechSynthesis.speaking && !window.speechSynthesis.pending) {
            finish(false);
          }
        }, 350);

        const maxMs = Math.min(45000, Math.max(9000, text.length * 140));
        endWatchdogRef.current = window.setTimeout(() => {
          window.speechSynthesis.cancel();
          finish(false);
        }, maxMs);
      };

      utterance.onboundary = () => {
        if (!finished) {
          options?.onBoundary?.();
        }
      };

      utterance.onend = () => {
        finish(false);
      };

      utterance.onerror = (event) => {
        if (event.error === 'interrupted' || event.error === 'canceled') {
          finish(false);
          return;
        }
        finish(true);
      };

      utteranceRef.current = utterance;
      window.speechSynthesis.speak(utterance);

      // Guard against browser TTS silently failing to start
      startWatchdogRef.current = window.setTimeout(() => {
        if (!started && !finished) {
          if (window.speechSynthesis.speaking) {
            started = true;
            options?.onStart?.();
          } else {
            window.speechSynthesis.cancel();
            finish(true);
          }
        }
      }, 2500);
    },
    [isSupported, clearWatchdogs]
  );

  return { isSupported, speak, cancel, unlock };
}
