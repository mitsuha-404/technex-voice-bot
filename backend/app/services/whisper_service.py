from io import BytesIO
import os
import re
import time

import numpy as np
from faster_whisper import WhisperModel
from faster_whisper.audio import decode_audio

from app.config import settings

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_SOUTH_ASIAN_LANGS = {"ur", "mr", "ne", "sa", "pa", "sd", "gu"}
_HALLUCINATION_PHRASES = {
    "thank you",
    "thank you.",
    "thanks for watching",
    "thanks for watching.",
    "thank you for watching",
    "thank you for watching.",
    "you",
    "you.",
}

_INITIAL_PROMPT = (
    "TECHNEX 2026 at SVPCET Nagpur. Questions are in English, Hindi, or Hinglish "
    "about events, rounds, venue, fees, prizes, coordinators, mentors, and faculty. "
    "Events: Hack The Hardware, Hackathon, Envision, Vortex, Gamers Conquest 3.0, "
    "APEX CTF, BIZCON 2026, Coastal Clash 3.0, Robo Sumo, Overdrive, "
    "TECHQUEST 2k26, Agentic Arena, DesignX Studio."
)


class WhisperService:
    def __init__(self) -> None:
        model_size = settings.whisper_model_size
        threads = min(settings.whisper_cpu_threads, os.cpu_count() or 6)
        print(f"[Whisper] Loading {model_size} model on CPU (int8, threads={threads})...")

        try:
            self.model = WhisperModel(
                model_size,
                device="cpu",
                compute_type="int8",
                cpu_threads=threads,
                num_workers=1,
                local_files_only=True,
            )
            self.loaded_offline = True
        except Exception:
            print(f"[Whisper] Local cache miss for {model_size}; downloading from Hugging Face...")
            self.model = WhisperModel(
                model_size,
                device="cpu",
                compute_type="int8",
                cpu_threads=threads,
                num_workers=1,
                local_files_only=False,
            )
            self.loaded_offline = False

        print(f"[Whisper] {model_size} model ready (offline_cache={self.loaded_offline})")

    def _run_transcribe(self, audio: np.ndarray, language: str | None):
        return self.model.transcribe(
            audio,
            beam_size=1,
            best_of=1,
            temperature=0.0,
            vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 400},
            condition_on_previous_text=False,
            no_speech_threshold=0.6,
            compression_ratio_threshold=2.2,
            log_prob_threshold=-0.9,
            language=language,
            initial_prompt=_INITIAL_PROMPT,
        )

    @staticmethod
    def _filter_segments(segments: list) -> tuple[str, int, float]:
        kept_texts: list[str] = []
        temperatures: list[float] = []

        for segment in segments:
            seg_text = segment.text.strip()
            if not seg_text:
                continue
            no_speech = getattr(segment, "no_speech_prob", 0.0) or 0.0
            logprob = getattr(segment, "avg_logprob", 0.0) or 0.0
            comp_ratio = getattr(segment, "compression_ratio", 1.0) or 1.0
            temp = getattr(segment, "temperature", 0.0) or 0.0

            if comp_ratio > 2.4:
                continue
            if no_speech > 0.6:
                continue
            if logprob < -0.88:
                continue
            if no_speech > 0.25 and logprob < -0.75:
                continue
            if seg_text.lower() in _HALLUCINATION_PHRASES and logprob < -0.65:
                continue

            kept_texts.append(seg_text)
            temperatures.append(temp)

        text = " ".join(kept_texts).strip()
        fallback_segments = sum(t > 0 for t in temperatures)
        max_temperature = max(temperatures, default=0.0)
        return text, fallback_segments, max_temperature

    def transcribe(self, audio_bytes: bytes, suffix: str = ".webm", language: str | None = None):
        total_start = time.perf_counter()

        preprocess_start = time.perf_counter()
        audio = decode_audio(BytesIO(audio_bytes), sampling_rate=16000)
        preprocess_ms = (time.perf_counter() - preprocess_start) * 1000

        # Skip Whisper completely on near-silent recordings
        if audio.size == 0 or float(np.sqrt(np.mean(audio * audio))) < 0.002:
            total_ms = (time.perf_counter() - total_start) * 1000
            return {
                "text": "",
                "language": "en",
                "timings_ms": {
                    "audio_preprocess": round(preprocess_ms, 1),
                    "transcription_prepare": 0.0,
                    "model_inference": 0.0,
                    "service_total": round(total_ms, 1),
                },
                "fallback_segments": 0,
                "max_temperature": 0.0,
            }

        prepare_start = time.perf_counter()
        segments, info = self._run_transcribe(audio, language=language)
        prepare_ms = (time.perf_counter() - prepare_start) * 1000

        inference_start = time.perf_counter()
        segments_list = list(segments)
        text, fallback_segments, max_temperature = self._filter_segments(segments_list)

        # Recover cleanly if Whisper auto-detected a neighboring language (e.g. Urdu/Marathi/Nepali)
        if language is None and info.language not in {"en", "hi"}:
            retry_lang = (
                "hi"
                if info.language in _SOUTH_ASIAN_LANGS
                else ("en" if info.language_probability < 0.7 else None)
            )
            if retry_lang is not None:
                retry_segments, retry_info = self._run_transcribe(audio, language=retry_lang)
                retry_text, retry_fb, retry_temp = self._filter_segments(list(retry_segments))
                if retry_text:
                    text = retry_text
                    fallback_segments = retry_fb
                    max_temperature = retry_temp
                    info = retry_info

        inference_ms = (time.perf_counter() - inference_start) * 1000
        total_ms = (time.perf_counter() - total_start) * 1000

        out_language = "hi" if (info.language == "hi" or _DEVANAGARI_RE.search(text)) else "en"

        timings_ms = {
            "audio_preprocess": round(preprocess_ms, 1),
            "transcription_prepare": round(prepare_ms, 1),
            "model_inference": round(inference_ms, 1),
            "service_total": round(total_ms, 1),
        }
        print(
            "[Whisper Timing] "
            f"preprocess={preprocess_ms:.1f}ms "
            f"prepare={prepare_ms:.1f}ms "
            f"inference={inference_ms:.1f}ms "
            f"total={total_ms:.1f}ms language={out_language} (raw={info.language}) "
            f"fallback_segments={fallback_segments} "
            f"max_temperature={max_temperature:.1f}"
        )
        return {
            "text": text,
            "language": out_language,
            "timings_ms": timings_ms,
            "fallback_segments": fallback_segments,
            "max_temperature": max_temperature,
        }
