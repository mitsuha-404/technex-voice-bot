import { MicVAD } from '@ricky0123/vad-web';
import { useEffect, useRef, useState } from 'react';

export type MicPermissionState = 'prompt' | 'granted' | 'denied' | 'unsupported';

interface UseMicVolumeResult {
  micVolume: number;
  rawRms: number;
  noiseFloor: number;
  isSpeechLikely: boolean;
  vadSpeechProbability: number;
  permissionState: MicPermissionState;
  error: string | null;
  stream: MediaStream | null;
}

const CALIBRATION_FRAMES = 10; // ~500ms at 20Hz
const MIN_NOISE_FLOOR = 0.006;
const MAX_NOISE_FLOOR = 0.08;

export function useMicVolume(enabled = true, pauseCalibration = false): UseMicVolumeResult {
  const [micVolume, setMicVolume] = useState(0);
  const [rawRms, setRawRms] = useState(0);
  const [noiseFloor, setNoiseFloor] = useState(0.015);
  const [isSpeechLikely, setIsSpeechLikely] = useState(false);
  const [vadSpeechProbability, setVadSpeechProbability] = useState(0);
  const [permissionState, setPermissionState] = useState<MicPermissionState>('prompt');
  const [error, setError] = useState<string | null>(null);
  const [stream, setStream] = useState<MediaStream | null>(null);

  const rafRef = useRef<number | null>(null);
  const pauseCalibrationRef = useRef(pauseCalibration);
  pauseCalibrationRef.current = pauseCalibration;

  useEffect(() => {
    if (!enabled) return;

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      setPermissionState('unsupported');
      setError('Microphone access is not supported in this browser.');
      return;
    }

    let cancelled = false;
    let activeStream: MediaStream | null = null;
    let audioCtx: AudioContext | null = null;
    let micVAD: MicVAD | null = null;

    async function initMic() {
      try {
        activeStream = await navigator.mediaDevices.getUserMedia({
          audio: {
            echoCancellation: true,
            noiseSuppression: true,
            autoGainControl: true,
          },
        });
        if (cancelled) {
          activeStream.getTracks().forEach((t) => t.stop());
          return;
        }

        setStream(activeStream);
        setPermissionState('granted');
        setError(null);

        const AudioCtx =
          window.AudioContext ||
          (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
        audioCtx = new AudioCtx();
        if (audioCtx.state === 'suspended') {
          await audioCtx.resume().catch(() => {});
        }

        let vadReady = false;
        let vadSpeechActive = false;
        let vadProbability = 0;

        try {
          micVAD = await MicVAD.new({
            audioContext: audioCtx,
            model: 'v5',
            baseAssetPath: '/vad/',
            onnxWASMBasePath: '/vad/onnx/',
            ortConfig: (ort) => {
              ort.env.logLevel = 'error';
              ort.env.wasm.wasmPaths = import.meta.env.DEV
  ? 'https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.1/dist/'
  : {
      mjs: '/vad/onnx/ort-wasm-simd-threaded.mjs',
      wasm: '/vad/onnx/ort-wasm-simd-threaded.wasm',
    };
            },
            positiveSpeechThreshold: 0.65,
            negativeSpeechThreshold: 0.45,
            redemptionMs: 700,
            preSpeechPadMs: 300,
            minSpeechMs: 500,
            submitUserSpeechOnPause: false,
            getStream: async () => {
              if (!activeStream) throw new Error('Microphone stream is not available');
              return activeStream;
            },
            pauseStream: async () => {},
            resumeStream: async () => activeStream!,
            onFrameProcessed: (probabilities) => {
              vadProbability = probabilities.isSpeech;
              vadSpeechActive = vadProbability >= 0.65;
              setVadSpeechProbability(vadProbability);
            },
            onVADMisfire: () => {
              vadSpeechActive = false;
            },
            onSpeechRealStart: () => {
              vadSpeechActive = true;
            },
            onSpeechEnd: () => {
              vadSpeechActive = false;
            },
          });
          await micVAD.start();
          vadReady = true;
        } catch (vadError) {
          console.warn('[VAD] Silero VAD unavailable; using RMS safety gate.', vadError);
        }

        const source = audioCtx.createMediaStreamSource(activeStream);
        const analyser = audioCtx.createAnalyser();
        analyser.fftSize = 1024;
        analyser.smoothingTimeConstant = 0.25;
        source.connect(analyser);

        const dataArray = new Uint8Array(analyser.fftSize);
        let lastPublishedAt = 0;
        let frameCount = 0;
        let floorEstimate = 0.015;
        let speechActive = false;

        const updateVolume = () => {
          if (cancelled) return;
          analyser.getByteTimeDomainData(dataArray);

          let sumSquares = 0;
          for (let i = 0; i < dataArray.length; i++) {
            const normalized = (dataArray[i] - 128) / 128;
            sumSquares += normalized * normalized;
          }
          const rms = Math.sqrt(sumSquares / dataArray.length);
          const now = performance.now();

          if (now - lastPublishedAt >= 50) {
            lastPublishedAt = now;
            frameCount += 1;

            const startThreshold = Math.max(0.032, floorEstimate * 2.4 + 0.015);
            const sustainThreshold = Math.max(0.020, floorEstimate * 1.6 + 0.008);

            if (!pauseCalibrationRef.current) {
              if (frameCount <= CALIBRATION_FRAMES) {
                const alpha = frameCount === 1 ? 1.0 : 0.25;
                floorEstimate = floorEstimate * (1 - alpha) + rms * alpha;
              } else if (!speechActive && rms < startThreshold) {
                floorEstimate = floorEstimate * 0.985 + rms * 0.015;
              }
              floorEstimate = Math.min(MAX_NOISE_FLOOR, Math.max(MIN_NOISE_FLOOR, floorEstimate));
            }

            if (speechActive) {
              speechActive = rms >= sustainThreshold;
            } else if (frameCount > 2) {
              speechActive = rms >= startThreshold;
            }

            const scaled = Math.min(
              1,
              Math.max(0, (rms - floorEstimate * 1.2) / Math.max(0.08, startThreshold * 2.2))
            );

            const combinedSpeechLikely = vadReady
              ? speechActive && vadSpeechActive
              : speechActive;

            setRawRms(rms);
            setNoiseFloor(floorEstimate);
            setIsSpeechLikely(combinedSpeechLikely);
            setMicVolume(scaled);
          }

          rafRef.current = requestAnimationFrame(updateVolume);
        };

        updateVolume();
      } catch (err) {
        if (cancelled) return;
        if (activeStream) {
          activeStream.getTracks().forEach((track) => track.stop());
          activeStream = null;
          setStream(null);
        }
        const errName = err instanceof DOMException ? err.name : '';
        const msg = err instanceof Error ? err.message : 'Microphone permission denied.';
        setPermissionState('denied');
        if (
          errName === 'NotAllowedError' ||
          errName === 'PermissionDeniedError' ||
          msg.toLowerCase().includes('permission') ||
          msg.toLowerCase().includes('denied')
        ) {
          setError('Microphone permission was denied. Please allow mic access to talk.');
        } else if (errName === 'NotFoundError' || errName === 'DevicesNotFoundError') {
          setError('No microphone device was found. Please connect a microphone.');
        } else {
          setError('Could not access microphone. Please check your audio device.');
        }
      }
    }

    initMic();

    return () => {
      cancelled = true;
      if (rafRef.current !== null) {
        cancelAnimationFrame(rafRef.current);
      }
      if (micVAD) {
        void micVAD.destroy();
        micVAD = null;
      }
      if (activeStream) {
        activeStream.getTracks().forEach((t) => t.stop());
      }
      if (audioCtx && audioCtx.state !== 'closed') {
        audioCtx.close().catch(() => {});
      }
    };
  }, [enabled]);

  return {
    micVolume,
    rawRms,
    noiseFloor,
    isSpeechLikely,
    vadSpeechProbability,
    permissionState,
    error,
    stream,
  };
}
