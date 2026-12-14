
import time

from fastapi import APIRouter, Request, UploadFile, File, HTTPException

from app.services.vocabulary import correct_vocabulary

router = APIRouter()


@router.post("/transcribe")
async def transcribe_audio(
    request: Request,
    audio: UploadFile | None = File(default=None)
):
    request_start = time.perf_counter()
    try:
        if audio is None:
            raise HTTPException(status_code=400, detail="Audio upload field 'audio' is required")

        upload_start = time.perf_counter()
        audio_bytes = await audio.read()
        upload_read_ms = (time.perf_counter() - upload_start) * 1000

        if not audio_bytes:
            raise HTTPException(status_code=400, detail="Empty audio file")

        suffix = ".webm"
        if audio.filename and "." in audio.filename:
            suffix = "." + audio.filename.rsplit(".", 1)[-1].lower()

        result = request.app.state.whisper.transcribe(
            audio_bytes,
            suffix=suffix
        )

        vocabulary_start = time.perf_counter()
        raw_text = result["text"]
        corrected_text = correct_vocabulary(raw_text)
        vocabulary_ms = (time.perf_counter() - vocabulary_start) * 1000
        timings_ms = {
            **result.get("timings_ms", {}),
            "upload_read": round(upload_read_ms, 1),
            "vocabulary_correction": round(vocabulary_ms, 1),
            "request_total": round((time.perf_counter() - request_start) * 1000, 1),
        }
        print(
            "[Transcribe Timing] "
            f"upload={upload_read_ms:.1f}ms vocabulary={vocabulary_ms:.1f}ms "
            f"request_total={timings_ms['request_total']:.1f}ms"
        )
        return {
            "text": corrected_text,
            "raw_text": raw_text,
            "language": result["language"],
            "timings_ms": timings_ms,
            "fallback_segments": result.get("fallback_segments", 0),
            "max_temperature": result.get("max_temperature", 0.0),
        }

    except HTTPException:
        raise

    except Exception as e:
        print(f"[Transcription Error] {e}")
        raise HTTPException(
            status_code=500,
            detail="Audio transcription failed"
        )

    finally:
        if audio is not None:
            await audio.close()
        
