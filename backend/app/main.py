from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, SessionLocal, engine
from app.routes.ask import router as ask_router
from app.routes.transcribe import router as transcribe_router
from app.services.database_search import refresh_cache
from app.services.whisper_service import WhisperService


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        count = refresh_cache(db)
        print(f"[Startup] Loaded {count} active knowledge entries into memory.")
    finally:
        db.close()

    print("[Startup] Loading Whisper...")
    app.state.whisper = WhisperService()
    print("[Startup] Whisper is ready!")

    yield


app = FastAPI(
    title="VoxFlow API",
    version="0.1.0",
    lifespan=lifespan
)

allowed_origins = list(
    dict.fromkeys(
        settings.cors_origins_list
        + [
            "http://localhost:5173",
            "http://localhost:5174",
            "http://127.0.0.1:5173",
            "http://127.0.0.1:5174",
        ]
    )
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ask_router)
app.include_router(transcribe_router)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}