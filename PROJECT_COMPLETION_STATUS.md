# TECHNEX 2026 Project Completion Status

## Current Status
- Backend and frontend voice pipeline are implemented, verified, and updated for TECHNEX 2026 at SVPCET Nagpur.
- Database-only FAQ matching remains the source of truth (61 active entries across 9 categories in `backend/voice_chatbot.db`).
- Knowledge seeding is additive by default; destructive reset requires `seed.py --reset`.
- Browser TTS (`window.speechSynthesis`) is used locally with completion and start-stall watchdogs; no external paid API or LLM is required.
- Physical live-room microphone acoustics and live Chrome/Edge audio playback must still be checked manually on the event laptop before opening to visitors.

## Completed Fixes & Improvements
- **Local Silero VAD (`useMicVolume.ts`)**:
  - Added browser-side Silero V5 VAD using `@ricky0123/vad-web@0.0.31`.
  - VAD and the `MediaRecorder` use the same existing `getUserMedia` stream; no duplicate microphone stream is opened.
  - RMS hysteresis and adaptive noise-floor detection are combined with a 0.65 Silero positive-speech threshold and 0.45 redemption threshold.
  - Local assets are served from `frontend/public/vad/` for the model, worklet, and ONNX Runtime WebAssembly files; no VAD CDN or external model download is used at runtime.
  - Pausing or destroying VAD only disconnects VAD processing and never stops the shared microphone stream.
- **Microphone & Recording Reliability (`useMicVolume.ts`, `useWhisper.ts`, `useVoiceAssistant.ts`)**:
  - Replaced fixed low RMS threshold (`0.015`) with adaptive ambient noise-floor calibration (10-frame startup calibration + slow idle adaptation, paused during `PROCESSING`/`SPEAKING`).
  - Added dual-threshold hysteresis (`startThreshold` vs `sustainThreshold`) and 2-frame (~100 ms) speech-onset confirmation so brief clicks/pops do not trigger recording.
  - Added minimum active speech guard (380 ms) and minimum blob size guard (1024 bytes) to discard transient noise spikes locally without calling `/transcribe`.
  - Added `1.25 s` silence stop, `12 s` max recording duration, synchronous recorder locking, `45 s` fetch timeout, `2.5 s` stop timeout, and `400 ms` post-action cooldown.
  - Preserved single shared `getUserMedia` stream and clean resource cleanup on unmount.
- **Whisper Accuracy, Language Guard & Latency (`whisper_service.py`, `vocabulary.py`, `config.py`)**:
  - Eliminated 20–40 s temperature-fallback loops by switching to single-pass decoding (`temperature=0.0`, `beam_size=1`, `best_of=1`) with segment-level hallucination filtering (`compression_ratio > 2.4`, `no_speech_prob > 0.6`, `avg_logprob < -0.88`, and low-confidence blank phrases).
  - Removed trailing Devanagari tokens from `initial_prompt` that triggered cross-script gibberish loops on noisy audio.
  - Added fast RMS silence bypass (`< 0.002` RMS returns in ~26 ms without invoking Whisper).
  - Added `local_files_only=True` offline-first model loading with Hugging Face fallback if cache is missing.
  - Added neighboring-language recovery (`ur`/`mr`/`ne`/`sa`/`pa` -> re-transcribe as `hi`, low-confidence unknown -> `en`) and normalized output language to `en`/`hi`.
  - Expanded context-aware vocabulary correction in `vocabulary.py` for all 13 event names (including `"in vision"` / `"n vision"` -> `"Envision"` with negative-context guard `"in vision care"`), `TECHNEX`, `SVPCET`, and all faculty/mentor/coordinator names.
  - Made `WHISPER_MODEL_SIZE` (default `small`) and `WHISPER_CPU_THREADS` (default `6`) configurable in `backend/app/config.py`.
- **Database Classification & Mixed-Query Fixes (`question_processor.py`, `database_search.py`, `main.py`)**:
  - Fixed `strip_supported_mixed_clause` so multi-part Technex queries like `"What is the venue and total rounds for Hackathon?"` preserve all relevant clauses while still dropping clearly out-of-context clauses (`"and tell me today's weather"`).
  - Fixed session context (`_session_last_category`) so it acts only as a `+0.5` tie-breaker on already-confident (`>= 82`) matches and cannot push unknown queries over threshold.
  - Expanded `_is_in_scope` keywords so relevant unseeded Technex queries (canteen, parking, certificates, etc.) cleanly return `UNKNOWN_IN_SCOPE` while off-topic queries return `OUT_OF_SCOPE`.
  - Merged `.env` `CORS_ORIGINS` with `5173` and `5174` (`localhost` & `127.0.0.1`) in `backend/app/main.py`.
- **TTS & No-Barge-In (`useSpeechSynthesis.ts`, `useVoiceAssistant.ts`)**:
  - `SPEAKING` state is set before queuing TTS; recording remains disabled while `PROCESSING` or `SPEAKING` (no barge-in interruption).
  - Added start-stall watchdog (2.5 s) and completion polling/max-duration watchdog so the orb never gets stuck in `SPEAKING` if Chrome drops `onend`.

## Verification Results
- **Active Python Environment**: `backend\.venv312\Scripts\python.exe` (Python 3.12.10, `faster-whisper`, `av`, `fastapi`, `sqlalchemy`, `rapidfuzz`).
- **Backend Unit Tests**: `20/20` tests pass in `0.428 s` (`python -m unittest discover -s tests -v`).
- **Frontend Production Build**: `npm.cmd run build` (`tsc -b && vite build`) passes cleanly in `1.87 s`.
- **Live HTTP E2E Integration (`uvicorn` on `127.0.0.1:8011`)**:
  - `GET /health` -> `200 {"status":"ok"}`.
  - `OPTIONS /ask` CORS preflight -> `200` for `localhost:5173`, `127.0.0.1:5173`, `localhost:5174`, `127.0.0.1:5174`.
  - Spoken WAV -> `POST /transcribe` -> `POST /ask`: all 4 Technex queries returned `ANSWERED`, `weather.wav` returned `OUT_OF_SCOPE`.
  - Invalid requests: empty `/ask` -> `400`, missing `/transcribe` audio -> `400`, corrupt audio -> `500`.
- **Live verification after local VAD integration**:
  - Backend unit suite: `20/20` pass.
  - Frontend TypeScript and Vite production build: pass.
  - Live `GET /health` on port `8000`: `200`.
  - Live `POST /ask` for Envision: `ANSWERED`, `85.7 ms` measured HTTP round trip in this environment.
  - Live `POST /ask` for weather: `OUT_OF_SCOPE`.
  - Vite page and local VAD model/worklet URLs: `200`.

## Measured Latency Benchmarks
- **Before optimization** (`small`, default temperature fallback on `test_audio.wav`): `30,475 ms – 39,987 ms` with hallucinated text (`max_temperature=1.0`).
- **After optimization** (`small`, `temperature=0.0`, `cpu_threads=6` over live HTTP `/transcribe` + `/ask`):
  - `envision.wav`: `/transcribe` `4,338.7 ms` (`preprocess=57.9`, `prepare=2241.4`, `inference=2021.2`, `vocab=11.8`), `/ask` `51.5 ms`, total API `4,390.3 ms`.
  - `hack_hardware.wav`: `/transcribe` `3,973.2 ms`, `/ask` `51.4 ms`, total API `4,024.6 ms`.
  - `apex_coastal.wav`: `/transcribe` `3,957.9 ms`, `/ask` `14.7 ms`, total API `3,972.6 ms`.
  - `robo_overdrive.wav`: `/transcribe` `3,969.9 ms`, `/ask` `18.2 ms`, total API `3,988.0 ms`.
  - `weather.wav`: `/transcribe` `3,675.5 ms`, `/ask` `49.4 ms`, total API `3,724.8 ms`.
  - `silence.wav` (direct service): `25.9 ms` (`text=''`).
  - `test_audio.wav` (direct service): `3,356.6 ms`, `text=''` (noise hallucination filtered cleanly).
  - **API Average / Max (`small`)**: `4,020.1 ms` avg / `4,390.3 ms` max. Adding `1,250 ms` silence wait = **`~5.27 s` avg / `~5.64 s` max** end-of-speech to TTS start (slightly above the 5.0 s target).
- **Alternative `base` model** (`temperature=0.0`, already cached locally in `~/.cache/huggingface/hub`):
  - Measured `1,051.6 ms` avg / `1,201.9 ms` max on the same samples (+ `1,250 ms` silence wait = **`~2.30 s` avg** end-of-speech to TTS start, comfortably under 5 seconds). Set `WHISPER_MODEL_SIZE=base` in `backend/.env` if speed <3 s is preferred over `small`'s higher Hindi/Hinglish accuracy.
- **Current recheck**:
  - The existing `test_audio.wav` with the `small` model was rejected as noise and returned empty text in `4,339.8 ms` service transcription time; this confirms the backend noise-hallucination filter is active.

## Offline Readiness
- **Verified offline**:
  - Whisper `base`, `small`, and `medium` weights are cached locally under `%USERPROFILE%\.cache\huggingface\hub` and load with `local_files_only=True`.
  - SQLite database (`backend/voice_chatbot.db`) and all Python/Vite bundle dependencies run 100% locally with zero external API/LLM/CDN calls.
  - Silero VAD model, worklet, and ONNX Runtime WebAssembly assets are bundled in `frontend/public/vad/` and were served successfully over the local Vite server.
  - Windows has offline English SAPI/OneCore TTS voices installed (`Microsoft David`, `Microsoft Mark`, `Microsoft Zira`).
- **Offline limitation**:
  - No offline Hindi (`hi-IN`) Windows speech pack is currently installed on this machine (`GetInstalledVoices` / OneCore registry showed only `en-US` voices). Hindi TTS in Chrome/Edge will use online browser voices unless the Windows Hindi Speech Pack is installed via Windows Settings -> Time & Language -> Speech.

## Event-Day Commands

Backend:
```powershell
cd "c:\Users\Vedanti\OneDrive\Desktop\voice bot\voice bot\backend"
.\.venv312\Scripts\python.exe seed.py
.\.venv312\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload-dir app
```

Frontend:
```powershell
cd "c:\Users\Vedanti\OneDrive\Desktop\voice bot\voice bot\frontend"
npm.cmd run dev -- --host 127.0.0.1
```

Open `http://127.0.0.1:5173` in Google Chrome or Microsoft Edge, tap anywhere once, and allow microphone access.

## Required Manual Checks Before Event
1. In Chrome/Edge, permit the microphone and speak one question each in English, Hindi, and Hinglish.
2. Verify the recognized question, displayed answer, and spoken TTS audio match.
3. Speak while the assistant is in `SPEAKING` state and confirm it ignores barge-in and resumes listening only after finishing.
4. Test ambient room noise in the actual event hall to confirm background chatter does not trigger phantom recordings.
5. Play background music alone and confirm no `/transcribe` request is started.
6. Play background music while speaking and confirm speech is recognized but uncertain/singing-only input is ignored or rejected.
7. For offline Hindi TTS, install the Windows Hindi (`hi-IN`) Speech Pack or verify Chrome/Edge online Hindi voices with Wi-Fi on/off.
