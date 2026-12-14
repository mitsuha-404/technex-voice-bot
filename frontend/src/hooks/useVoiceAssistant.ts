import { useCallback, useEffect, useRef, useState } from 'react';
import { askQuestion } from '../services/api';
import type { OrbState } from '../types/assistant';
import { useMicVolume } from './useMicVolume';
import { useWhisper } from './useWhisper';
import { useSpeechSynthesis } from './useSpeechSynthesis';

interface UseVoiceAssistantResult {
  orbState: OrbState;
  micVolume: number;
  speechPulse: number;
  statusMessage: string | null;
  recognizedText: string | null;
  answerText: string | null;
  needsTap: boolean;
  handleTapToStart: () => void;
}

const DEVANAGARI_RE = /[\u0900-\u097F]/;
const ONSET_REQUIRED_FRAMES = 2; // ~100ms consecutive speech before starting MediaRecorder
const MIN_ACTIVE_SPEECH_MS = 380; // Discard brief noise spikes (<380ms total active speech)
const SILENCE_STOP_MS = 1250;
const MAX_RECORDING_MS = 12000;
const POST_ACTION_COOLDOWN_MS = 400;

export function useVoiceAssistant(): UseVoiceAssistantResult {
  const [orbState, setOrbState] = useState<OrbState>('IDLE');
  const [speechPulse, setSpeechPulse] = useState(0);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [recognizedText, setRecognizedText] = useState<string | null>(null);
  const [answerText, setAnswerText] = useState<string | null>(null);
  const [hasInteracted, setHasInteracted] = useState(false);

  const sessionIdRef = useRef(`session-${Date.now()}`);
  const stateRef = useRef<OrbState>('IDLE');
  const recordingRef = useRef(false);
  const finalizingRef = useRef(false);
  const silenceTimerRef = useRef<number | null>(null);
  const maxRecordingTimerRef = useRef<number | null>(null);
  const inFlightRef = useRef(false);
  const speechEndAtRef = useRef<number | null>(null);
  const answerReadyAtRef = useRef<number | null>(null);
  const onsetFramesRef = useRef(0);
  const activeSpeechMsRef = useRef(0);
  const lastActiveSampleAtRef = useRef<number | null>(null);
  const cooldownUntilRef = useRef(0);

  const updateState = useCallback((next: OrbState) => {
    stateRef.current = next;
    setOrbState(next);
  }, []);

  const pauseCalibration = orbState === 'PROCESSING' || orbState === 'SPEAKING';
  const { micVolume, isSpeechLikely, permissionState, error: micError, stream } =
    useMicVolume(hasInteracted, pauseCalibration);

  const {
    isRecording,
    isTranscribing,
    startRecording,
    stopRecording,
    discardRecording,
  } = useWhisper(stream);

  const {
    isSupported: ttsSupported,
    speak,
    cancel: cancelSpeech,
    unlock: unlockTts,
  } = useSpeechSynthesis();

  const handleTapToStart = useCallback(() => {
    if (hasInteracted) return;
    unlockTts();
    setHasInteracted(true);
  }, [hasInteracted, unlockTts]);

  const clearSilenceTimer = useCallback(() => {
    if (silenceTimerRef.current !== null) {
      window.clearTimeout(silenceTimerRef.current);
      silenceTimerRef.current = null;
    }
  }, []);

  const clearMaxRecordingTimer = useCallback(() => {
    if (maxRecordingTimerRef.current !== null) {
      window.clearTimeout(maxRecordingTimerRef.current);
      maxRecordingTimerRef.current = null;
    }
  }, []);

  const speakReply = useCallback(
    (text: string, lang: 'en' | 'hi') => {
      if (!ttsSupported) {
        cooldownUntilRef.current = performance.now() + POST_ACTION_COOLDOWN_MS;
        updateState('IDLE');
        setStatusMessage('Text-to-speech is not supported in this browser.');
        return;
      }

      // Transition to SPEAKING before queuing TTS so recording stays strictly blocked (no barge-in)
      updateState('SPEAKING');
      speak(text, lang, {
        onStart: () => {
          const startedAt = performance.now();
          const endToSpeechMs =
            speechEndAtRef.current === null
              ? null
              : startedAt - speechEndAtRef.current;
          const answerToSpeechMs =
            answerReadyAtRef.current === null
              ? null
              : startedAt - answerReadyAtRef.current;
          console.info(
            `[Voice Latency] end_of_speech_to_tts_start=${endToSpeechMs?.toFixed(1) ?? 'n/a'}ms ` +
              `answer_to_tts_start=${answerToSpeechMs?.toFixed(1) ?? 'n/a'}ms`
          );
          updateState('SPEAKING');
          setSpeechPulse((p) => p + 1);
        },
        onBoundary: () => {
          setSpeechPulse((p) => p + 1);
        },
        onEnd: () => {
          cooldownUntilRef.current = performance.now() + POST_ACTION_COOLDOWN_MS;
          onsetFramesRef.current = 0;
          updateState('IDLE');
          setStatusMessage(null);
          speechEndAtRef.current = null;
          answerReadyAtRef.current = null;
        },
        onError: () => {
          cooldownUntilRef.current = performance.now() + POST_ACTION_COOLDOWN_MS;
          onsetFramesRef.current = 0;
          updateState('IDLE');
          setStatusMessage('Could not play voice response.');
          speechEndAtRef.current = null;
          answerReadyAtRef.current = null;
        },
      });
    },
    [speak, ttsSupported, updateState]
  );

  const handleFinalSpeech = useCallback(
    async (transcript: string, detectedLang: 'en' | 'hi') => {
      const cleaned = transcript.trim();

      if (cleaned.length < 2 || inFlightRef.current) {
        cooldownUntilRef.current = performance.now() + POST_ACTION_COOLDOWN_MS;
        setStatusMessage('I did not catch that. Please try speaking again.');
        updateState('IDLE');
        return;
      }

      console.log(`[Whisper] text="${cleaned}" language=${detectedLang}`);
      setRecognizedText(cleaned);
      setAnswerText(null);

      inFlightRef.current = true;
      clearSilenceTimer();
      updateState('PROCESSING');
      setStatusMessage(null);

      const tStart = performance.now();

      try {
        const askStart = performance.now();
        const res = await askQuestion(
          cleaned,
          detectedLang,
          sessionIdRef.current
        );
        const askMs = performance.now() - askStart;

        console.log('[API Response]', res);
        setAnswerText(res.answer);
        answerReadyAtRef.current = performance.now();
        console.info(`[Voice Latency] ask_http=${askMs.toFixed(1)}ms`);
        speakReply(res.answer, res.language);
      } catch (err) {
        console.error('[API Error]', err);
        setStatusMessage('Backend is unreachable. Please check the server.');

        const errorMessage =
          detectedLang === 'hi'
            ? 'माफ़ कीजिए, अभी सर्वर से संपर्क नहीं हो पा रहा है।'
            : 'Sorry, I cannot reach the server right now.';

        setAnswerText(errorMessage);
        speakReply(errorMessage, detectedLang);
      } finally {
        console.log(
          `[Latency] Total processing: ${(performance.now() - tStart).toFixed(1)}ms`
        );
        inFlightRef.current = false;
      }
    },
    [clearSilenceTimer, speakReply, updateState]
  );

  const finalizeRecording = useCallback(async () => {
    if (!recordingRef.current || finalizingRef.current) return;

    finalizingRef.current = true;
    recordingRef.current = false;
    onsetFramesRef.current = 0;
    clearSilenceTimer();
    clearMaxRecordingTimer();

    const activeSpeechMs = activeSpeechMsRef.current;
    activeSpeechMsRef.current = 0;
    lastActiveSampleAtRef.current = null;

    // Discard short transient noise spikes locally without hitting Whisper
    if (activeSpeechMs < MIN_ACTIVE_SPEECH_MS) {
      await discardRecording();
      cooldownUntilRef.current = performance.now() + 250;
      speechEndAtRef.current = null;
      finalizingRef.current = false;
      updateState('IDLE');
      return;
    }

    if (speechEndAtRef.current !== null) {
      console.info(
        `[Voice Pipeline] silence_wait=${(performance.now() - speechEndAtRef.current).toFixed(1)}ms`
      );
    }
    updateState('PROCESSING');

    try {
      const result = await stopRecording();
      const cleaned = result.text?.trim() ?? '';

      if (!cleaned) {
        cooldownUntilRef.current = performance.now() + POST_ACTION_COOLDOWN_MS;
        setStatusMessage('I did not catch that. Please try again.');
        updateState('IDLE');
        return;
      }

      const detectedLang: 'en' | 'hi' =
        result.language === 'hi' || DEVANAGARI_RE.test(cleaned) ? 'hi' : 'en';

      await handleFinalSpeech(cleaned, detectedLang);
    } catch (err) {
      console.error('[Whisper Error]', err);
      cooldownUntilRef.current = performance.now() + POST_ACTION_COOLDOWN_MS;
      setStatusMessage('Could not transcribe audio. Please try again.');
      updateState('IDLE');
    } finally {
      finalizingRef.current = false;
    }
  }, [
    clearMaxRecordingTimer,
    clearSilenceTimer,
    discardRecording,
    handleFinalSpeech,
    stopRecording,
    updateState,
  ]);

  // Monitor adaptive speech detection, require onset confirmation, and stop after 1.25s of silence
  useEffect(() => {
    if (!hasInteracted || permissionState !== 'granted') return;

    if (
      stateRef.current === 'PROCESSING' ||
      stateRef.current === 'SPEAKING' ||
      inFlightRef.current ||
      finalizingRef.current
    ) {
      onsetFramesRef.current = 0;
      return;
    }

    const now = performance.now();
    if (now < cooldownUntilRef.current && !recordingRef.current) {
      onsetFramesRef.current = 0;
      return;
    }

    if (isSpeechLikely) {
      clearSilenceTimer();

      if (recordingRef.current) {
        updateState('LISTENING');
        if (lastActiveSampleAtRef.current !== null) {
          activeSpeechMsRef.current += Math.min(120, now - lastActiveSampleAtRef.current);
        }
        lastActiveSampleAtRef.current = now;
        return;
      }

      onsetFramesRef.current += 1;
      if (
        onsetFramesRef.current >= ONSET_REQUIRED_FRAMES &&
        !isRecording &&
        !isTranscribing
      ) {
        recordingRef.current = true;
        speechEndAtRef.current = null;
        activeSpeechMsRef.current = ONSET_REQUIRED_FRAMES * 50;
        lastActiveSampleAtRef.current = now;
        updateState('LISTENING');
        setStatusMessage(null);

        clearMaxRecordingTimer();
        maxRecordingTimerRef.current = window.setTimeout(() => {
          void finalizeRecording();
        }, MAX_RECORDING_MS);

        startRecording().catch((err) => {
          console.error('[Recording Error]', err);
          recordingRef.current = false;
          onsetFramesRef.current = 0;
          activeSpeechMsRef.current = 0;
          lastActiveSampleAtRef.current = null;
          clearMaxRecordingTimer();
          updateState('IDLE');
          setStatusMessage('Could not start microphone recording.');
        });
      }
    } else {
      onsetFramesRef.current = 0;
      lastActiveSampleAtRef.current = null;

      if (recordingRef.current && silenceTimerRef.current === null) {
        speechEndAtRef.current = now;
        silenceTimerRef.current = window.setTimeout(() => {
          silenceTimerRef.current = null;
          void finalizeRecording();
        }, SILENCE_STOP_MS);
      }
    }
  }, [
    micVolume,
    isSpeechLikely,
    permissionState,
    hasInteracted,
    isRecording,
    isTranscribing,
    startRecording,
    finalizeRecording,
    clearSilenceTimer,
    clearMaxRecordingTimer,
    updateState,
  ]);

  useEffect(() => {
    return () => {
      clearSilenceTimer();
      clearMaxRecordingTimer();
      cancelSpeech();
    };
  }, [clearSilenceTimer, clearMaxRecordingTimer, cancelSpeech]);

  const displayMessage = !hasInteracted
    ? 'Tap anywhere to start'
    : micError ??
      (permissionState === 'denied'
        ? 'Please allow microphone access.'
        : statusMessage);

  return {
    orbState,
    micVolume: orbState === 'LISTENING' ? micVolume : 0,
    speechPulse,
    statusMessage: displayMessage,
    recognizedText,
    answerText,
    needsTap: !hasInteracted,
    handleTapToStart,
  };
}
