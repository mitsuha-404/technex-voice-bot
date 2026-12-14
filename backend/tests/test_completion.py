import asyncio
from io import BytesIO
from types import SimpleNamespace
import time
import unittest
import wave

from fastapi import HTTPException
import numpy as np
from starlette.datastructures import UploadFile

from app.database import SessionLocal
from app.main import allowed_origins, health_check
from app.routes.ask import AskRequest, ask_question
from app.routes.transcribe import transcribe_audio
from app.services.database_search import refresh_cache, search_knowledge_result, SearchStatus
from app.services.vocabulary import correct_vocabulary
from app.services.whisper_service import WhisperService


class FakeDatabase:
    def add(self, _row):
        pass

    def commit(self):
        pass


def _make_silent_wav(seconds: float = 1.0, sample_rate: int = 16000) -> bytes:
    buf = BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * int(seconds * sample_rate))
    return buf.getvalue()


class CompletionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db = SessionLocal()
        try:
            cls.entry_count = refresh_cache(db)
        finally:
            db.close()

    def test_database_is_loaded(self):
        self.assertGreaterEqual(self.entry_count, 50)

    def test_basic_envision_match(self):
        result = search_knowledge_result("Tell me about Envision", "en")
        self.assertEqual(result.status, SearchStatus.ANSWERED)
        self.assertIn("Envision", result.answer)

    def test_hindi_and_hinglish_matches(self):
        hinglish = search_knowledge_result("Envision ke baare mein batao", "hi")
        self.assertEqual(hinglish.status, SearchStatus.ANSWERED)
        self.assertIn("एनविज़न", hinglish.answer)

        hindi_dates = search_knowledge_result("टेकनेक्स कब है?", "hi")
        self.assertEqual(hindi_dates.status, SearchStatus.ANSWERED)
        self.assertIn("19 और 20 दिसंबर", hindi_dates.answer)

        hindi_rounds = search_knowledge_result("हैकथॉन में कितने राउंड हैं?", "hi")
        self.assertEqual(hindi_rounds.status, SearchStatus.ANSWERED)
        self.assertIn("3 राउंड्स", hindi_rounds.answer)

    def test_people_match(self):
        result = search_knowledge_result("Who are the faculty coordinators?", "en")
        self.assertEqual(result.status, SearchStatus.ANSWERED)
        self.assertIn("Shankar", result.answer)

        mentors = search_knowledge_result("Who are the mentors of Technex?", "en")
        self.assertEqual(mentors.status, SearchStatus.ANSWERED)
        self.assertIn("Vaibhav Varma", mentors.answer)

    def test_out_of_scope(self):
        for text in (
            "What is the weather today?",
            "Tell me a joke",
            "Recommend a movie",
            "What is the stock market doing?",
            "Who is the Prime Minister of India?",
            "आज मौसम कैसा है?",
        ):
            with self.subTest(text=text):
                result = search_knowledge_result(text, "en")
                self.assertEqual(result.status, SearchStatus.OUT_OF_SCOPE)

    def test_mixed_question_preserves_supported_clause(self):
        result = search_knowledge_result(
            "What is Envision and also tell me today's weather?",
            "en",
        )
        self.assertEqual(result.status, SearchStatus.ANSWERED)
        self.assertIn("Envision", result.answer)

        venue_and_rounds = search_knowledge_result(
            "What is the venue and total rounds for Hackathon?",
            "en",
        )
        self.assertEqual(venue_and_rounds.status, SearchStatus.ANSWERED)
        self.assertIn("3 stages", venue_and_rounds.answer)

    def test_unknown_relevant_question(self):
        for text in (
            "What is the canteen menu at Technex?",
            "Is parking available during Technex at SVPCET?",
        ):
            with self.subTest(text=text):
                result = search_knowledge_result(text, "en")
                self.assertEqual(result.status, SearchStatus.UNKNOWN_IN_SCOPE)

    def test_session_context_does_not_force_false_positive(self):
        session_id = "isolation-session"
        first = search_knowledge_result("Tell me about Envision", "en", session_id=session_id)
        self.assertEqual(first.status, SearchStatus.ANSWERED)
        followup_unknown = search_knowledge_result(
            "What is the dress code for Technex judges?",
            "en",
            session_id=session_id,
        )
        self.assertEqual(followup_unknown.status, SearchStatus.UNKNOWN_IN_SCOPE)

    def test_context_vocabulary_correction(self):
        self.assertIn("Envision", correct_vocabulary("Tell me about in vision"))
        self.assertIn("Envision", correct_vocabulary("N vision rounds at Technex"))
        self.assertIn("Abhinav Singh", correct_vocabulary("Who is Abhinav Singh"))
        self.assertEqual(
            correct_vocabulary("This is innovation for a product"),
            "This is innovation for a product",
        )
        self.assertEqual(
            correct_vocabulary("She works in vision care research"),
            "She works in vision care research",
        )

    def test_all_official_event_names_return_answers_rounds_and_coordinators(self):
        names = (
            "Hack The Hardware",
            "Hackathon",
            "Envision",
            "Vortex",
            "Gamers Conquest 3.0",
            "APEX CTF",
            "BIZCON 2026",
            "Coastal Clash 3.0",
            "Robo Sumo",
            "Overdrive",
            "TECHQUEST 2k26",
            "Agentic Arena",
            "DesignX Studio",
        )
        for name in names:
            with self.subTest(name=name, query="overview"):
                result = search_knowledge_result(f"Tell me about {name}", "en")
                self.assertEqual(result.status, SearchStatus.ANSWERED)
            with self.subTest(name=name, query="rounds_venue"):
                rounds_res = search_knowledge_result(
                    f"What is the venue and how many rounds in {name}?",
                    "en",
                )
                self.assertEqual(rounds_res.status, SearchStatus.ANSWERED)
            with self.subTest(name=name, query="coordinators"):
                coord_res = search_knowledge_result(
                    f"Who are the coordinators for {name}?",
                    "en",
                )
                self.assertEqual(coord_res.status, SearchStatus.ANSWERED)

    def test_all_official_event_names_are_normalized_by_transcription_vocabulary(self):
        cases = {
            "TECHNEX": "technex",
            "Hack The Hardware": "hack the hard ware",
            "Hackathon": "hack a thon",
            "Envision": "en vision",
            "Vortex": "vortex",
            "Gamers Conquest 3.0": "gamers conquest",
            "APEX CTF": "apex c t f",
            "BIZCON 2026": "bizcon",
            "Coastal Clash 3.0": "coastal clash",
            "Robo Sumo": "robosumo",
            "Overdrive": "overdrive",
            "TECHQUEST 2k26": "tech quest 2k26",
            "Agentic Arena": "agentic arena",
            "DesignX Studio": "design x studio",
        }
        for official_name, transcript_variant in cases.items():
            with self.subTest(event=official_name):
                corrected = correct_vocabulary(f"TECHNEX {transcript_variant}")
                self.assertIn(official_name, corrected)

    def test_ambiguous_questions_return_unknown_or_answer_only_with_specific_overlap(self):
        ambiguous = search_knowledge_result("Tell me about the technex event details", "en")
        self.assertIn(
            ambiguous.status,
            (SearchStatus.ANSWERED, SearchStatus.UNKNOWN_IN_SCOPE),
        )
        unrelated = search_knowledge_result("Who won yesterday's cricket match?", "en")
        self.assertEqual(unrelated.status, SearchStatus.OUT_OF_SCOPE)

    def test_database_matching_latency_is_bounded(self):
        start = time.perf_counter()
        result = search_knowledge_result("Tell me about Envision", "en")
        elapsed_ms = (time.perf_counter() - start) * 1000
        self.assertEqual(result.status, SearchStatus.ANSWERED)
        self.assertLess(elapsed_ms, 100.0)

    def test_health_and_cors_origins(self):
        self.assertEqual(health_check(), {"status": "ok"})
        for origin in (
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:5174",
            "http://127.0.0.1:5174",
        ):
            self.assertIn(origin, allowed_origins)

    def test_frontend_ask_payload_contract_returns_expected_response(self):
        payload = AskRequest.model_validate({
            "text": "Tell me about Envision",
            "language": "en",
            "session_id": "frontend-session",
        })
        response = ask_question(payload, FakeDatabase())
        self.assertEqual(response.outcome, SearchStatus.ANSWERED)
        self.assertTrue(response.answer)

    def test_empty_ask_payload_returns_400_instead_of_422(self):
        payload = AskRequest.model_validate({
            "text": "",
            "language": "en",
            "session_id": "frontend-session",
        })
        with self.assertRaises(HTTPException) as raised:
            ask_question(payload, FakeDatabase())
        self.assertEqual(raised.exception.status_code, 400)

    def test_missing_and_empty_transcribe_uploads_return_400(self):
        request = SimpleNamespace(app=SimpleNamespace(state=SimpleNamespace()))
        with self.assertRaises(HTTPException) as missing_exc:
            asyncio.run(transcribe_audio(request, audio=None))
        self.assertEqual(missing_exc.exception.status_code, 400)

        empty_upload = UploadFile(file=BytesIO(b""), filename="empty.webm")
        with self.assertRaises(HTTPException) as empty_exc:
            asyncio.run(transcribe_audio(request, audio=empty_upload))
        self.assertEqual(empty_exc.exception.status_code, 400)

    def test_invalid_audio_payload_returns_500_cleanly(self):
        class BrokenWhisper:
            def transcribe(self, _audio_bytes, suffix):
                raise RuntimeError("corrupt audio container")

        request = SimpleNamespace(
            app=SimpleNamespace(state=SimpleNamespace(whisper=BrokenWhisper()))
        )
        bad_upload = UploadFile(file=BytesIO(b"not-a-valid-audio-file"), filename="bad.webm")
        with self.assertRaises(HTTPException) as raised:
            asyncio.run(transcribe_audio(request, audio=bad_upload))
        self.assertEqual(raised.exception.status_code, 500)

    def test_whisper_service_silence_and_segment_filters(self):
        fake_service = WhisperService.__new__(WhisperService)
        # Direct silence skip without invoking model
        silent_wav = _make_silent_wav(1.0)
        res = fake_service.transcribe(silent_wav, suffix=".wav")
        self.assertEqual(res["text"], "")
        self.assertEqual(res["timings_ms"]["model_inference"], 0.0)

        # Segment filtering drops high-compression repetition & low-confidence hallucinations
        noisy_seg = SimpleNamespace(
            text="Thank you.",
            no_speech_prob=0.31,
            avg_logprob=-0.93,
            compression_ratio=1.03,
            temperature=0.0,
        )
        loop_seg = SimpleNamespace(
            text="repeat repeat repeat",
            no_speech_prob=0.05,
            avg_logprob=-0.4,
            compression_ratio=3.2,
            temperature=0.0,
        )
        valid_seg = SimpleNamespace(
            text=" Tell me about Envision.",
            no_speech_prob=0.01,
            avg_logprob=-0.30,
            compression_ratio=0.75,
            temperature=0.0,
        )
        filtered_text, _, _ = WhisperService._filter_segments([noisy_seg, loop_seg, valid_seg])
        self.assertEqual(filtered_text, "Tell me about Envision.")

    def test_transcribe_response_matches_frontend_shape(self):
        class FakeWhisper:
            def transcribe(self, _audio_bytes, suffix):
                self.suffix = suffix
                return {
                    "text": "Tell me about in vision at technex",
                    "language": "en",
                    "timings_ms": {
                        "audio_preprocess": 3.0,
                        "transcription_prepare": 4.0,
                        "model_inference": 5.0,
                        "service_total": 12.0,
                    },
                    "fallback_segments": 0,
                    "max_temperature": 0.0,
                }

        whisper = FakeWhisper()
        request = SimpleNamespace(app=SimpleNamespace(
            state=SimpleNamespace(whisper=whisper)
        ))
        upload = UploadFile(
            file=BytesIO(b"audio payload"),
            filename="recording.webm",
        )
        response = asyncio.run(transcribe_audio(request, upload))
        self.assertIn("Envision", response["text"])
        self.assertEqual(response["raw_text"], "Tell me about in vision at technex")
        self.assertEqual(response["language"], "en")
        self.assertEqual(response["fallback_segments"], 0)
        self.assertEqual(response["max_temperature"], 0.0)
        self.assertEqual(whisper.suffix, ".webm")
        for key in ("audio_preprocess", "transcription_prepare", "model_inference",
                    "upload_read", "vocabulary_correction", "request_total"):
            self.assertIn(key, response["timings_ms"])


if __name__ == "__main__":
    unittest.main()
