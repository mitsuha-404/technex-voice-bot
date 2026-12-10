
from faster_whisper import WhisperModel

print("Loading Whisper...")
model = WhisperModel(
    "small",
    device="cpu",
    compute_type="int8"
)

print("Model loaded!")
print("Next, we'll test it with a recorded audio file.")
