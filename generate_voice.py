
import subprocess
import wave
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline

VOICE = "am_michael"
SPEECH_SPEED = 0.95

pipeline = KPipeline(
    lang_code="a",
    repo_id="hexgrad/Kokoro-82M",
    device="cpu"
)

Path("audio").mkdir(exist_ok=True)

# Narration aligned with the existing video scenes
scenes = [
    {
        "start": 0,
        "end": 4,
        "text": "Let's learn Python variables."
    },
    {
        "start": 4,
        "end": 12,
        "text": (
            "A variable gives a name to a value. "
            "Here, the name refers to the string Python."
        )
    },
    {
        "start": 12,
        "end": 25,
        "text": (
            "Let's write some code. "
            "First, assign the string Python "
            "to a variable called name. "
            "Then, use the print function "
            "to display its value."
        )
    },
    {
        "start": 25,
        "end": 35,
        "text": (
            "When we run this code, "
            "Python assigns the value and then "
            "prints it to the terminal."
        )
    },
    {
        "start": 35,
        "end": 45,
        "text": (
            "Remember, variables give names to values "
            "so you can reuse them. "
            "Follow PowerShell Academy for more."
        )
    }
]


def run(command):
    subprocess.run(command, check=True)


def get_duration(filename):
    with wave.open(str(filename), "rb") as audio:
        return audio.getnframes() / audio.getframerate()


def timestamp(seconds):
    milliseconds = round(seconds * 1000)
    hours, remainder = divmod(milliseconds, 3600000)
    minutes, remainder = divmod(remainder, 60000)
    secs, millis = divmod(remainder, 1000)

    return (
        f"{hours:02}:{minutes:02}:"
        f"{secs:02},{millis:03}"
    )


subtitle_entries = []
audio_files = []

for index, scene in enumerate(scenes):

    raw_file = Path(f"audio/raw_{index}.wav")
    final_file = Path(f"audio/scene_{index}.wav")

    duration = scene["end"] - scene["start"]

    print(f"Generating narration for scene {index + 1}")

    # Generate speech using Piper
    subprocess.run(
        [
            "piper",
            "--model", VOICE_MODEL,
            "--output_file", str(raw_file)
        ],
        input=scene["text"],
        text=True,
        check=True
    )

    actual_duration = get_duration(raw_file)

    # Speed up narration slightly if it exceeds
    # the available scene duration.
    speed = max(1.0, actual_duration / duration)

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

    # Split narration into short subtitle groups.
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
            spoken_duration * len(chunk) / len(words)
        )

        end = elapsed + chunk_duration

        subtitle_entries.append(
            f"{len(subtitle_entries) + 1}\n"
            f"{timestamp(elapsed)} --> "
            f"{timestamp(end)}\n"
            f"{' '.join(chunk)}\n"
        )

        elapsed = end


# Combine individual audio scenes
with open("audio/concat.txt", "w") as file:
    for audio_file in audio_files:
        file.write(f"file '{audio_file.name}'\n")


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


# Combine video, voiceover and subtitles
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

print("Voiceover and subtitles added successfully!")
