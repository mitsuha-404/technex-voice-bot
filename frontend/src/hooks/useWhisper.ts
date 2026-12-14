import { useCallback, useEffect, useRef, useState } from 'react';

const API_BASE_URL =
  (import.meta.env.VITE_API_BASE_URL as string | undefined) ||
  'http://127.0.0.1:8000';

const MIN_VALID_BLOB_BYTES = 1024;
const TRANSCRIBE_TIMEOUT_MS = 45000;

export interface TranscriptionResponse {
  text: string;
  raw_text: string;
  language: string;
  timings_ms?: Record<string, number>;
  fallback_segments?: number;
  max_temperature?: number;
}

export function useWhisper(stream: MediaStream | null) {
  const [isRecording, setIsRecording] = useState(false);
  const [isTranscribing, setIsTranscribing] = useState(false);

  const recorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const recordingStartedAtRef = useRef<number | null>(null);
  const lockRef = useRef(false);

  const startRecording = useCallback(async () => {
    if (lockRef.current || recorderRef.current) return;
    if (!stream?.active) {
      throw new Error('Microphone stream is not available');
    }

    lockRef.current = true;
    try {
      const mimeType = [
        'audio/webm;codecs=opus',
        'audio/webm',
        'audio/mp4',
      ].find((candidate) => MediaRecorder.isTypeSupported(candidate));
      const recorder = mimeType
        ? new MediaRecorder(stream, { mimeType })
        : new MediaRecorder(stream);

      chunksRef.current = [];
      recorderRef.current = recorder;

      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data);
        }
      };

      recorder.start(250);
      recordingStartedAtRef.current = performance.now();
      setIsRecording(true);
    } catch (error) {
      recorderRef.current = null;
      chunksRef.current = [];
      recordingStartedAtRef.current = null;
      throw error;
    } finally {
      lockRef.current = false;
    }
  }, [stream]);

  const discardRecording = useCallback(async () => {
    const recorder = recorderRef.current;
    if (!recorder) {
      chunksRef.current = [];
      recordingStartedAtRef.current = null;
      setIsRecording(false);
      return;
    }

    if (recorder.state !== 'inactive') {
      await new Promise<void>((resolve) => {
        const timer = window.setTimeout(resolve, 400);
        recorder.onstop = () => {
          window.clearTimeout(timer);
          resolve();
        };
        recorder.onerror = () => {
          window.clearTimeout(timer);
          resolve();
        };
        try {
          recorder.stop();
        } catch {
          window.clearTimeout(timer);
          resolve();
        }
      });
    }

    recorderRef.current = null;
    chunksRef.current = [];
    recordingStartedAtRef.current = null;
    setIsRecording(false);
  }, []);

  const stopRecording = useCallback(async (): Promise<TranscriptionResponse> => {
    const recorder = recorderRef.current;

    if (!recorder || recorder.state === 'inactive') {
      recorderRef.current = null;
      chunksRef.current = [];
      recordingStartedAtRef.current = null;
      setIsRecording(false);
      throw new Error('No active recording');
    }

    setIsTranscribing(true);

    try {
      const stopStartedAt = performance.now();
      const audioBlob = await new Promise<Blob>((resolve, reject) => {
        const stopTimeout = window.setTimeout(() => {
          reject(new Error('Audio recorder timed out while stopping'));
        }, 2500);

        recorder.onstop = () => {
          window.clearTimeout(stopTimeout);
          resolve(
            new Blob(chunksRef.current, {
              type: recorder.mimeType || 'audio/webm',
            })
          );
        };
        recorder.onerror = () => {
          window.clearTimeout(stopTimeout);
          reject(new Error('Audio recorder encountered an error'));
        };

        recorder.stop();
      });

      const finalizeMs = performance.now() - stopStartedAt;
      const recordingMs =
        recordingStartedAtRef.current === null
          ? 0
          : stopStartedAt - recordingStartedAtRef.current;

      if (audioBlob.size < MIN_VALID_BLOB_BYTES) {
        return {
          text: '',
          raw_text: '',
          language: 'en',
          timings_ms: { recording_discarded_empty: Math.round(recordingMs) },
        };
      }

      const mimeType = audioBlob.type.split(';')[0].toLowerCase();
      const extension =
        mimeType === 'audio/webm'
          ? 'webm'
          : mimeType === 'audio/mp4'
            ? 'mp4'
            : mimeType === 'audio/ogg'
              ? 'ogg'
              : 'webm';

      const formData = new FormData();
      formData.append('audio', audioBlob, `recording.${extension}`);

      const controller = new AbortController();
      const fetchTimeout = window.setTimeout(
        () => controller.abort(),
        TRANSCRIBE_TIMEOUT_MS
      );

      const requestStartedAt = performance.now();
      let response: Response;
      try {
        response = await fetch(`${API_BASE_URL}/transcribe`, {
          method: 'POST',
          body: formData,
          signal: controller.signal,
        });
      } finally {
        window.clearTimeout(fetchTimeout);
      }

      if (!response.ok) {
        throw new Error(`Transcription failed: ${response.status}`);
      }

      const result = (await response.json()) as TranscriptionResponse;
      const requestMs = performance.now() - requestStartedAt;
      console.info(
        `[Voice Pipeline] recording=${recordingMs.toFixed(1)}ms ` +
          `recorder_finalization=${finalizeMs.toFixed(1)}ms ` +
          `transcribe_http=${requestMs.toFixed(1)}ms ` +
          `backend=${result.timings_ms?.service_total ?? 'n/a'}ms`
      );
      return result;
    } finally {
      if (recorder.state === 'recording' || recorder.state === 'paused') {
        try {
          recorder.stop();
        } catch {
          // Ignore cleanup stop errors
        }
      }
      recorderRef.current = null;
      chunksRef.current = [];
      recordingStartedAtRef.current = null;
      setIsRecording(false);
      setIsTranscribing(false);
    }
  }, []);

  useEffect(() => {
    return () => {
      const recorder = recorderRef.current;
      if (recorder && recorder.state !== 'inactive') {
        try {
          recorder.stop();
        } catch {
          // Ignore unmount cleanup errors
        }
      }
    };
  }, []);

  return {
    isRecording,
    isTranscribing,
    startRecording,
    stopRecording,
    discardRecording,
  };
}
