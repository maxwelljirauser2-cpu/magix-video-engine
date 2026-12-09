
import json
import subprocess
import wave
import numpy as np
import soundfile as sf

from pathlib import Path
from kokoro import KPipeline

# Load dynamic lesson
lesson = json.loads(
    Path("lesson.json").read_text(encoding="utf-8")
)

scenes = lesson["scenes"]

VOICE = "am_adam"
SPEECH_SPEED = 0.95

print(
    f'Generating narration for {lesson["topic"]}',
    flush=True
)

pipeline = KPipeline(
    lang_code="a",
    repo_id="hexgrad/Kokoro-82M",
    device="cpu"
)

Path("audio").mkdir(exist_ok=True)


def run(command):

    subprocess.run(
        command, check=True
    )


def get_duration(filename):

    with wave.open(str(filename), "rb") as audio:

        return (
            audio.getnframes()
            / audio.getframerate()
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


subtitle_entries = []
audio_files = []

for index, scene in enumerate(scenes):

    raw_file = Path(
        f"audio/raw_{index}.wav"
    )

    final_file = Path(
        f"audio/scene_{index}.wav"
    )

    duration = (
        scene["end"] - scene["start"]
    )

    print(
        f"Generating scene {index + 1}",
        flush=True
    )

    audio_chunks = []

    generator = pipeline(
        scene["text"],
        voice=VOICE,
        speed=SPEECH_SPEED,
        split_pattern=r"\n+"
    )

    for graphemes, phonemes, audio in generator:

        if audio is not None:

            audio_chunks.append(
                audio.detach().cpu().numpy()
            )

    if not audio_chunks:
        raise RuntimeError("No audio generated")

    combined_audio = np.concatenate(
        audio_chunks
    )

    sf.write(
        str(raw_file),
        combined_audio,
        24000,
        subtype="PCM_16"
    )

    actual_duration = get_duration(raw_file)

    speed = max(
        1.0,
        actual_duration / duration
    )

    if speed > 1.15:

        print(
            f"WARNING: Scene {index + 1} "
            "narration may sound rushed.",
            flush=True
        )

    audio_filter = (
        f"atempo={speed},"
        f"apad,atrim=duration={duration}"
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

    # Generate subtitles
    words = scene["text"].split()

    chunks = [
        words[i:i + 6]
        for i in range(0, len(words), 6)
    ]

    spoken_duration = min(
        duration,
        actual_duration / speed
    )

    elapsed = scene["start"]

    for chunk in chunks:

        chunk_duration = (
            spoken_duration
            * len(chunk)
            / len(words)
        )

        end = elapsed + chunk_duration

        subtitle_entries.append(
            f"{len(subtitle_entries) + 1}\n"
            f"{timestamp(elapsed)} --> "
            f"{timestamp(end)}\n"
            f"{' '.join(chunk)}\n"
        )

        elapsed = end


# Combine narration
with open(
    "audio/concat.txt", "w",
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


# Save subtitles
Path("subtitles.srt").write_text(
    "\n".join(subtitle_entries),
    encoding="utf-8"
)


# Create final video
run([
    "ffmpeg", "-y",
    "-i", "python_lesson.mp4",
    "-i", "narration.wav",
    "-vf",
    (
        "subtitles=subtitles.srt:"
        "force_style='FontName=DejaVu Sans,"
        "FontSize=13,"
        "PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00000000,"
        "BorderStyle=3,"
        "Outline=2,"
        "Alignment=2,"
        "MarginV=65'"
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
    "Dynamic lesson completed successfully!",
    flush=True
)
