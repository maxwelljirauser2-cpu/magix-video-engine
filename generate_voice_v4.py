
import json
import numpy as np
import soundfile as sf

from pathlib import Path
from kokoro import KPipeline

SAMPLE_RATE = 24000
PAUSE = 0.35

OUTPUT = Path("v4_audio")
OUTPUT.mkdir(exist_ok=True)

# Load storyboard

with open("storyboard.json", encoding="utf-8") as f:
    storyboard = json.load(f)

VOICE = storyboard.get("voice", "am_adam")
SPEED = storyboard.get("speed", 0.95)

scenes = storyboard["scenes"]

if not scenes:
    raise ValueError("Storyboard contains no scenes")

scene_ids = [scene["id"] for scene in scenes]

if len(scene_ids) != len(set(scene_ids)):
    raise ValueError("Duplicate scene IDs")

print(f'Generating: {storyboard["topic"]}')
print(f"Voice: {VOICE}")
print(f"Total scenes: {len(scenes)}")

# Initialize Kokoro

pipeline = KPipeline(
    lang_code="a",
    repo_id="hexgrad/Kokoro-82M",
    device="cpu"
)

timeline = []
audio_parts = []
cursor = 0

pause_audio = np.zeros(
    int(PAUSE * SAMPLE_RATE),
    dtype=np.float32
)

# Generate narration for each scene

for index, scene in enumerate(scenes):

    scene_id = scene["id"]
    narration = scene["narration"].strip()

    if not narration:
        raise ValueError(
            f"Empty narration: {scene_id}"
        )

    print(
        f"Scene {index + 1}: {scene_id}",
        flush=True
    )

    chunks = []

    generator = pipeline(
        narration,
        voice=VOICE,
        speed=SPEED
    )

    for graphemes, phonemes, audio in generator:

        if audio is not None:
            chunks.append(
                audio.detach().cpu().numpy()
            )

    if not chunks:
        raise RuntimeError(
            f"No audio generated for {scene_id}"
        )

    speech = np.concatenate(chunks)

    duration = len(speech) / SAMPLE_RATE
    start = cursor / SAMPLE_RATE
    speech_end = start + duration

    filename = OUTPUT / f"scene_{index + 1:03d}.wav"

    sf.write(
        str(filename),
        speech,
        SAMPLE_RATE,
        subtype="PCM_16"
    )

    audio_parts.append(speech)
    audio_parts.append(pause_audio)

    cursor += len(speech) + len(pause_audio)

    timeline.append({
        "id": scene_id,
        "type": scene["type"],
        "text": narration,
        "start": round(start, 6),
        "speech_end": round(speech_end, 6),
        "end": round(cursor / SAMPLE_RATE, 6),
        "duration": round(duration, 6),
        "audio_file": str(filename)
    })

    print(
        f"Duration: {duration:.2f}s",
        flush=True
    )

# Combine narration

narration = np.concatenate(audio_parts)

sf.write(
    "v4_narration.wav",
    narration,
    SAMPLE_RATE,
    subtype="PCM_16"
)

# Save timeline

Path("v4_timeline.json").write_text(
    json.dumps(timeline, indent=2),
    encoding="utf-8"
)

print("\nNarration generated successfully!")

print(
    f"Total duration: "
    f"{len(narration) / SAMPLE_RATE:.2f}s"
)
