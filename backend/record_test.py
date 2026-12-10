
import sounddevice as sd
from scipy.io.wavfile import write
from faster_whisper import WhisperModel

SAMPLE_RATE = 16000
DURATION = 10

print("Loading Whisper Medium...")

model = WhisperModel(
    "medium",
    device="cpu",
    compute_type="int8"
)

print("\nRecording for 10 seconds...")
print("Speak now!")

audio = sd.rec(
    int(DURATION * SAMPLE_RATE),
    samplerate=SAMPLE_RATE,
    channels=1,
    dtype="float32",
    device=1
)

sd.wait()

audio_int16 = (audio.squeeze() * 32767).astype("int16")
write("test_audio.wav", SAMPLE_RATE, audio_int16)

print("\nRecording saved!")

for language in [None, "hi", "en"]:
    print("\nTesting language:", language or "AUTO")

    segments, info = model.transcribe(
        "test_audio.wav",
        beam_size=5,
        language=language,
        initial_prompt="TECHNEX SVPCET. टेक्नेक्स क्या है? इस साल के कोऑर्डिनेटर्स कौन हैं? रजिस्ट्रेशन डेस्क कहाँ है? नागपुर."
    )

    print("Detected:", info.language)
    print("Transcription:")

    for segment in segments:
        print(segment.text)

print("\nALL TESTS COMPLETE!")

