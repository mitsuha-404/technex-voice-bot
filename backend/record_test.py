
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

print("\nTesting English transcription")

segments, _info = model.transcribe(
    "test_audio.wav",
    beam_size=5,
    language="en",
    initial_prompt="TECHNEX SVPCET. What is the event venue? Who are this year's coordinators?"
)

print("Transcription:")
for segment in segments:
    print(segment.text)

print("\nALL TESTS COMPLETE!")

