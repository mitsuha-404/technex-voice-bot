import { useCallback, useEffect, useRef } from 'react';

interface SpeakOptions {
  onStart?: () => void;
  onBoundary?: () => void;
  onEnd?: () => void;
  onError?: () => void;
}

interface UseSpeechSynthesisResult {
  isSupported: boolean;
  speak: (text: string, options?: SpeakOptions) => void;
  cancel: () => void;
  unlock: () => void;
}

function waitForVoices(synthesis: SpeechSynthesis): {
  promise: Promise<SpeechSynthesisVoice[]>;
  cancel: () => void;
} {
  let resolveVoices: (voices: SpeechSynthesisVoice[]) => void = () => {};
  let timeoutId: number | null = null;
  let settled = false;

  const promise = new Promise<SpeechSynthesisVoice[]>((resolve) => {
    resolveVoices = resolve;
  });

  const finish = (voices: SpeechSynthesisVoice[]) => {
    if (settled) return;
    settled = true;
    synthesis.removeEventListener('voiceschanged', onVoicesChanged);
    if (timeoutId !== null) window.clearTimeout(timeoutId);
    resolveVoices(voices);
  };

  const onVoicesChanged = () => {
    const voices = synthesis.getVoices();
    if (voices.length) finish(voices);
  };

  synthesis.addEventListener('voiceschanged', onVoicesChanged);
  timeoutId = window.setTimeout(() => finish(synthesis.getVoices()), 1500);

  // Recheck after subscribing so voices loaded between the initial check and listener setup aren't missed.
  const voices = synthesis.getVoices();
  if (voices.length) finish(voices);

  return {
    promise,
    cancel: () => finish([]),
  };
}

function pickVoice(voices: SpeechSynthesisVoice[]): SpeechSynthesisVoice | null {
  return (
    voices.find((voice) => voice.lang.toLowerCase().startsWith('en-in')) ||
    voices.find((voice) => voice.lang.toLowerCase().startsWith('en')) ||
    null
  );
}

/**
 * Browser speechSynthesis wrapper for English voice output.
 * Includes completion and start-stall watchdogs so the assistant never gets stuck in SPEAKING.
 */
export function useSpeechSynthesis(): UseSpeechSynthesisResult {
  const isSupported = typeof window !== 'undefined' && 'speechSynthesis' in window;
  const utteranceRef = useRef<SpeechSynthesisUtterance | null>(null);
  const startWatchdogRef = useRef<number | null>(null);
  const endWatchdogRef = useRef<number | null>(null);
  const pollTimerRef = useRef<number | null>(null);
  const requestIdRef = useRef(0);
  const voiceWaitCancelRef = useRef<(() => void) | null>(null);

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
      requestIdRef.current += 1;
      voiceWaitCancelRef.current?.();
      voiceWaitCancelRef.current = null;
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
    requestIdRef.current += 1;
    voiceWaitCancelRef.current?.();
    voiceWaitCancelRef.current = null;
    clearWatchdogs();
    utteranceRef.current = null;
    window.speechSynthesis.cancel();
  }, [isSupported, clearWatchdogs]);

  const speak = useCallback(
    (text: string, options?: SpeakOptions) => {
      if (!isSupported || !text.trim()) {
        options?.onError?.();
        return;
      }

      const requestId = ++requestIdRef.current;
      voiceWaitCancelRef.current?.();
      voiceWaitCancelRef.current = null;
      clearWatchdogs();
      window.speechSynthesis.cancel();

      const voiceWait = waitForVoices(window.speechSynthesis);
      voiceWaitCancelRef.current = voiceWait.cancel;

      void (async () => {
        const voices = await voiceWait.promise;
        if (voiceWaitCancelRef.current === voiceWait.cancel) {
          voiceWaitCancelRef.current = null;
        }
        if (requestId !== requestIdRef.current) return;

        const voice = pickVoice(voices);

        const utterance = new SpeechSynthesisUtterance(text);
        utterance.lang = 'en-IN';
        utterance.rate = 1.0;
        if (voice) utterance.voice = voice;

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
      })();
    },
    [isSupported, clearWatchdogs]
  );

  return { isSupported, speak, cancel, unlock };
}
