
import json
import numpy as np
import soundfile as sf

from pathlib import Path
from kokoro import KPipeline

VOICE = "am_adam"
SPEECH_SPEED = 0.95
SAMPLE_RATE = 24000
PAUSE = 0.35

OUTPUT = Path("manim_audio")
OUTPUT.mkdir(exist_ok=True)

pipeline = KPipeline(
    lang_code="a",
    repo_id="hexgrad/Kokoro-82M",
    device="cpu"
)

segments = [
    {
        "id": "hook",
        "text": "Still creating a separate variable for every value?"
    },
    {
        "id": "transform",
        "text": "Python gives you a better way. Use a list instead."
    },
    {
        "id": "elements",
        "text": "A list stores multiple values in a single variable."
    },
    {
        "id": "indices",
        "text": "Every element has an index. Python starts counting from zero."
    },
    {
        "id": "access_first",
        "text": "To access the first element, use index zero."
    },
    {
        "id": "output_first",
        "text": "Python retrieves the first value and prints ten."
    },
    {
        "id": "access_second",
        "text": "What happens if we change the index to one?"
    },
    {
        "id": "output_second",
        "text": "Exactly! Python returns twenty."
    },
    {
        "id": "takeaway",
        "text": "One list. Multiple values. Learn Python by doing, at PowerShell Academy."
    }
]

timeline = []
audio_parts = []
cursor = 0

pause_audio = np.zeros(
    int(PAUSE * SAMPLE_RATE),
    dtype=np.float32
)

for segment in segments:

    print(
        f'Generating: {segment["id"]}',
        flush=True
    )

    chunks = []

    generator = pipeline(
        segment["text"],
        voice=VOICE,
        speed=SPEECH_SPEED
    )

    for graphemes, phonemes, audio in generator:

        if audio is not None:

            chunks.append(
                audio.detach().cpu().numpy()
            )

    if not chunks:
        raise RuntimeError(
            f'No audio for {segment["id"]}'
        )

    speech = np.concatenate(chunks)

    duration = len(speech) / SAMPLE_RATE
    start = cursor / SAMPLE_RATE
    end = start + duration

    filename = OUTPUT / f'{segment["id"]}.wav'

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
        "id": segment["id"],
        "text": segment["text"],
        "start": round(start, 6),
        "speech_end": round(end, 6),
        "end": round(cursor / SAMPLE_RATE, 6),
        "duration": round(duration, 6),
        "audio_file": str(filename)
    })

    print(
        f'Duration: {duration:.2f}s',
        flush=True
    )

# Combine all narration segments

narration = np.concatenate(audio_parts)

sf.write(
    "manim_narration.wav",
    narration,
    SAMPLE_RATE,
    subtype="PCM_16"
)

# Save measured audio timeline

Path("manim_timeline.json").write_text(
    json.dumps(timeline, indent=2),
    encoding="utf-8"
)

print(
    f"Total narration duration: "
    f"{len(narration) / SAMPLE_RATE:.2f}s",
    flush=True
)

print(
    "Manim narration generated successfully!",
    flush=True
)
