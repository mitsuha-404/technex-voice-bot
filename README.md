# TECHNEX 2026 Voice Assistant (SVPCET Nagpur)

A voice-powered AI assistant with a 3D holographic orb interface for **TECHNEX 2026** at **St. Vincent Pallotti College of Engineering and Technology (SVPCET), Nagpur** (19–20 December 2026). Uses local **Faster-Whisper** speech-to-text forced to English, strict **SQLite + RapidFuzz** database matching (no external LLM, no hallucinations), and English **Web Speech API** synthesis.

---

## Pipeline

```mermaid
flowchart LR
    A["Speak (Mic + RMS Gate + Local Silero VAD)"] --> B["LISTENING (1.25s Silence Stop)"]
    B --> C["POST /transcribe (Whisper + Vocabulary Correction)"]
    C --> D["POST /ask (DB Classification)"]
    D -- "ANSWERED" --> E["English DB Answer"]
    D -- "UNKNOWN_IN_SCOPE" --> F["Help Desk Redirect"]
    D -- "OUT_OF_SCOPE" --> G["TECHNEX Scope Redirect"]
    E --> H["SPEAKING (No Barge-In)"]
    F --> H
    G --> H
    H --> A
```

---

## Setup & Run

> **Browser:** Use **Google Chrome** or **Microsoft Edge**.

### 1. Environment Files
Create `backend/.env` and `frontend/.env` (see [`.env.example`](.env.example)):

```env
# backend/.env
DATABASE_URL=sqlite:///./voice_chatbot.db
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174
MATCH_THRESHOLD=70
WHISPER_MODEL_SIZE=small
WHISPER_CPU_THREADS=6
```
*(Tip: `WHISPER_MODEL_SIZE=base` is also cached locally and cuts transcription latency to ~1.1 s if faster response is preferred over `small`'s higher English accuracy.)*

```env
# frontend/.env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

### 2. Backend (Python 3.12)
```powershell
cd backend
.\.venv312\Scripts\python.exe seed.py
.\.venv312\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload-dir app
```

### 3. Frontend
```powershell
cd frontend
npm.cmd install
npm.cmd run dev -- --host 127.0.0.1
```

Open `http://127.0.0.1:5173` in Chrome or Edge, tap anywhere once to unlock audio, and allow microphone access.

---

## Running Tests

```powershell
cd backend
.\.venv312\Scripts\python.exe -m unittest discover -s tests -v
```

```powershell
cd frontend
npm.cmd run build
```

### Local Silero VAD Assets

The frontend uses the installed `@ricky0123/vad-web` package together with a locally served Silero V5 ONNX model.
The model, worklet, and ONNX Runtime WebAssembly files are stored under `frontend/public/vad/`.
No VAD CDN is required. The VAD reuses the same `MediaStream` as the `MediaRecorder`; it does not open a second microphone stream.

For an event laptop, keep `frontend/public/vad/` in the production build and serve the frontend over `http://127.0.0.1:5173`.
Chrome or Edge microphone permission is still required.

---

## Adding Questions & Answers

Edit entries in `backend/seed.py`, run `.\.venv312\Scripts\python.exe seed.py`, and restart the backend server.
Seeding is additive/updating by default; use `seed.py --reset` only if you want to clear existing database entries and conversation logs.
The English-only runtime always returns `answer_en`; existing database records, including the legacy `answer_hi` values, are retained. The language migration does not require reseeding or resetting the database.
