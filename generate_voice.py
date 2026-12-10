
import json
import re
import subprocess
import numpy as np
import soundfile as sf

from pathlib import Path
from kokoro import KPipeline


# =====================================
# Configuration
# =====================================

VOICE = "am_adam"
SPEECH_SPEED = 0.95
SAMPLE_RATE = 24000

WORDS_PER_CAPTION = 6
PHRASE_PAUSE = 0.10

lesson = json.loads(
    Path("lesson.json").read_text(
        encoding="utf-8"
    )
)

scenes = lesson["scenes"]

Path("audio").mkdir(exist_ok=True)

print(
    f'Generating narration for {lesson["topic"]}',
    flush=True
)

pipeline = KPipeline(
    lang_code="a",
    repo_id="hexgrad/Kokoro-82M",
    device="cpu"
)


# =====================================
# Utility functions
# =====================================

def run(command):

    subprocess.run(
        command,
        check=True
    )


def timestamp(seconds):

    milliseconds = round(seconds * 1000)

    hours, remainder = divmod(
        milliseconds, 3600000
    )

    minutes, remainder = divmod(
        remainder, 60000
    )

    secs, millis = divmod(
        remainder, 1000
    )

    return (
        f"{hours:02}:{minutes:02}:"
        f"{secs:02},{millis:03}"
    )


def split_phrases(text):

    sentences = re.split(
        r"(?<=[.!?;])\s+",
        text.strip()
    )

    phrases = []

    for sentence in sentences:

        words = sentence.split()

        while words:

            count = min(
                WORDS_PER_CAPTION,
                len(words)
            )

            # Avoid leaving a single word
            # in the next caption.
            if len(words) - count == 1:
                count += 1

            phrases.append(
                " ".join(words[:count])
            )

            words = words[count:]

    return phrases


def generate_audio(text):

    chunks = []

    generator = pipeline(
        text,
        voice=VOICE,
        speed=SPEECH_SPEED,
        split_pattern=r"\n+"
    )

    for graphemes, phonemes, audio in generator:

        if audio is not None:

            chunks.append(
                audio.detach().cpu().numpy()
            )

    if not chunks:

        raise RuntimeError(
            f"No audio generated for: {text}"
        )

    return np.concatenate(chunks)


def tempo_filter(speed):

    filters = []

    while speed > 2.0:

        filters.append("atempo=2.0")
        speed /= 2.0

    filters.append(
        f"atempo={speed:.8f}"
    )

    return ",".join(filters)


# =====================================
# Generate narration and subtitles
# =====================================

subtitle_entries = []
audio_files = []
audio_timeline = []

for index, scene in enumerate(scenes):

    scene_start = float(scene["start"])
    scene_end = float(scene["end"])

    scene_duration = (
        scene_end - scene_start
    )

    print(
        f"Generating scene {index + 1}",
        flush=True
    )

    phrases = split_phrases(
        scene["text"]
    )

    if not phrases:
        raise ValueError("Empty scene narration")

    phrase_audio = []
    phrase_timings = []

    elapsed = 0.0

    for phrase_index, phrase in enumerate(phrases):

        audio = generate_audio(phrase)

        duration = (
            len(audio) / SAMPLE_RATE
        )

        phrase_timings.append({
            "text": phrase,
            "start": elapsed,
            "end": elapsed + duration
        })

        phrase_audio.append(audio)

        elapsed += duration

        if phrase_index < len(phrases) - 1:

            pause = np.zeros(
                int(
                    PHRASE_PAUSE * SAMPLE_RATE
                ),
                dtype=np.float32
            )

            phrase_audio.append(pause)

            elapsed += (
                len(pause) / SAMPLE_RATE
            )

    combined_audio = np.concatenate(
        phrase_audio
    )

    actual_duration = (
        len(combined_audio) / SAMPLE_RATE
    )

    raw_file = Path(
        f"audio/raw_{index}.wav"
    )

    final_file = Path(
        f"audio/scene_{index}.wav"
    )

    sf.write(
        str(raw_file),
        combined_audio,
        SAMPLE_RATE,
        subtype="PCM_16"
    )

    # Preserve natural narration whenever
    # it fits within the scene.
    speed = max(
        1.0,
        actual_duration /
        max(0.1, scene_duration - 0.10)
    )

    if speed > 1.15:

        print(
            f"WARNING: Scene {index + 1} "
            f"requires {speed:.2f}x speed. "
            "Consider shortening narration.",
            flush=True
        )

    audio_filter = (
        f"{tempo_filter(speed)},"
        f"apad,"
        f"atrim=duration={scene_duration}"
    )

    run([
        "ffmpeg", "-y",
        "-i", str(raw_file),
        "-af", audio_filter,
        "-ar", "44100",
        "-ac", "1",
        str(final_file)
    ])

    audio_files.append(final_file)

    adjusted_phrases = []

    for phrase in phrase_timings:

        start = (
            scene_start
            + phrase["start"] / speed
        )

        end = min(
            scene_end,
            scene_start
            + phrase["end"] / speed
        )

        if end <= start:
            continue

        subtitle_entries.append(
            f"{len(subtitle_entries) + 1}\n"
            f"{timestamp(start)} --> "
            f"{timestamp(end)}\n"
            f'{phrase["text"]}\n'
        )

        adjusted_phrases.append({
            "text": phrase["text"],
            "start": round(start, 3),
            "end": round(end, 3)
        })

    audio_timeline.append({
        "scene": index + 1,
        "start": scene_start,
        "end": scene_end,
        "spoken_duration": round(
            actual_duration / speed, 3
        ),
        "speed": round(speed, 3),
        "phrases": adjusted_phrases
    })


# =====================================
# Combine narration
# =====================================

with open(
    "audio/concat.txt",
    "w",
    encoding="utf-8"
) as file:

    for audio_file in audio_files:

        file.write(
            f"file '{audio_file.name}'\n"
        )


run([
    "ffmpeg", "-y",
    "-f", "concat",
    "-safe", "0",
    "-i", "audio/concat.txt",
    "-c:a", "pcm_s16le",
    "narration.wav"
])


# =====================================
# Save synchronized subtitles
# =====================================

Path("subtitles.srt").write_text(
    "\n".join(subtitle_entries),
    encoding="utf-8"
)


# Save phrase timings for future
# audio-driven visual animations.

Path("audio_timeline.json").write_text(
    json.dumps(
        audio_timeline,
        indent=2
    ),
    encoding="utf-8"
)


# =====================================
# Subtitle styling
# =====================================

subtitle_style = (
    "FontName=DejaVu Sans,"
    "FontSize=7,"
    "PrimaryColour=&H00FFFFFF,"
    "OutlineColour=&H80000000,"
    "BackColour=&H80000000,"
    "BorderStyle=3,"
    "Outline=1,"
    "Shadow=0,"
    "Alignment=2,"
    "MarginL=20,"
    "MarginR=20,"
    "MarginV=24"
)


# =====================================
# Generate final video
# =====================================

run([
    "ffmpeg", "-y",
    "-i", "python_lesson.mp4",
    "-i", "narration.wav",
    "-vf",
    (
        "subtitles=subtitles.srt:"
        f"force_style='{subtitle_style}'"
    ),
    "-map", "0:v:0",
    "-map", "1:a:0",
    "-c:v", "libx264",
    "-preset", "fast",
    "-crf", "23",
    "-c:a", "aac",
    "-b:a", "128k",
    "-pix_fmt", "yuv420p",
    "-movflags", "+faststart",
    "-shortest",
    "python_lesson_final.mp4"
])

print(
    "Magix Video Engine V2.1 completed!",
    flush=True
)
