
name: Magix Video Engine V5 - Automation

on:
  workflow_dispatch:
    inputs:
      lesson_json:
        description: "Dynamic lesson JSON from Make.com"
        required: false
        type: string
        default: ""

permissions:
  contents: read

jobs:
  generate-video:
    runs-on: ubuntu-latest
    timeout-minutes: 30

    steps:
      - name: Checkout Repository
        uses: actions/checkout@v4

      - name: Setup Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Prepare Dynamic Lesson
        env:
          LESSON_JSON: ${{ inputs.lesson_json }}
        run: |
          python - <<'PY'
          import os
          import json
          from pathlib import Path

          payload = os.environ.get("LESSON_JSON", "").strip()

          if payload:
              lesson = json.loads(payload)
              print("Using dynamic lesson from Make.com")
          else:
              lesson = json.loads(
                  Path("lesson.json").read_text()
              )
              print("Using existing lesson.json")

          required = [
              "series", "episode", "topic",
              "hook", "concept_heading",
              "explanation", "visual_value",
              "visual_label", "code", "output",
              "code_explanation", "takeaway",
              "cta", "website", "scenes", "facebook"
          ]

          for key in required:
              if key not in lesson:
                  raise ValueError(f"Missing field: {key}")

          if len(lesson["scenes"]) != 5:
              raise ValueError("Exactly five scenes required")

          timings = [
              (0, 4), (4, 12), (12, 25),
              (25, 35), (35, 45)
          ]

          for scene, (start, end) in zip(
              lesson["scenes"], timings
          ):
              if (scene["start"], scene["end"]) != (start, end):
                  raise ValueError("Invalid scene timing")
              if not scene["text"].strip():
                  raise ValueError("Empty narration")

          if not 1 <= len(lesson["code"]) <= 6:
              raise ValueError("Expected 1 to 6 code lines")

          Path("lesson.json").write_text(
              json.dumps(lesson, indent=2, ensure_ascii=False),
              encoding="utf-8"
          )

          print(f'Episode: {lesson["episode"]}')
          print(f'Topic: {lesson["topic"]}')
          PY

      - name: Install System Dependencies
        run: |
          sudo apt-get update
          sudo apt-get install -y \
            ffmpeg \
            espeak-ng \
            libsndfile1 \
            fonts-dejavu-core \
            fonts-dejavu-mono

      - name: Cache AI Models
        uses: actions/cache@v4
        with:
          path: |
            ~/.cache/huggingface
            ~/.cache/pip
          key: kokoro-v1-${{ runner.os }}

      - name: Install Python Dependencies
        run: |
          python -m pip install --upgrade pip

          python -m pip install torch \
            --index-url https://download.pytorch.org/whl/cpu

          python -m pip install \
            Pillow \
            kokoro==0.9.4 \
            soundfile \
            numpy

      - name: Generate Animated Video
        run: python -u generate_video.py

      - name: Generate Natural AI Voiceover
        run: python -u generate_voice.py

      - name: Verify Final Video
        run: |
          test -s python_lesson_final.mp4

          ffprobe -v error -select_streams a:0 \
            -show_entries stream=codec_name \
            -of csv=p=0 python_lesson_final.mp4 | grep -q aac

      - name: Upload Final Video
        uses: actions/upload-artifact@v4
        with:
          name: magix-video-${{ github.run_id }}
          path: |
            python_lesson_final.mp4
            narration.wav
            subtitles.srt
            lesson.json
          retention-days: 1
          if-no-files-found: error
