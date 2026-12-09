
import json
import subprocess

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

# Load dynamic lesson
lesson = json.loads(
    Path("lesson.json").read_text(encoding="utf-8")
)

WIDTH = 1080
HEIGHT = 1920
FPS = 24
DURATION = lesson["scenes"][-1]["end"]

# Brand colors
BG = "#0B1426"
WHITE = "#FFFFFF"
CYAN = "#38BDF8"
YELLOW = "#FFD343"
GREEN = "#86EFAC"
MUTED = "#94A3B8"

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def font(size, bold=False, mono=False):

    if mono:
        name = "DejaVuSansMono.ttf"
    elif bold:
        name = "DejaVuSans-Bold.ttf"
    else:
        name = "DejaVuSans.ttf"

    return ImageFont.truetype(
        FONT_DIR + name, size
    )


TITLE = font(70, bold=True)
HEADING = font(52, bold=True)
BODY = font(42)
SMALL = font(32)


def fitted_font(draw, text, size, max_width,
                bold=False, mono=False):

    while size > 12:

        selected = font(
            size, bold=bold, mono=mono
        )

        if draw.textlength(
            text, font=selected
        ) <= max_width:
            return selected

        size -= 2

    return font(12, bold=bold, mono=mono)


def centered(draw, text, y, selected_font, color):

    draw.text(
        (WIDTH // 2, y),
        text,
        font=selected_font,
        fill=color,
        anchor="mt"
    )


def heading(draw, text, y, color=YELLOW, size=60):

    selected = fitted_font(
        draw, text, size, 940, bold=True
    )

    centered(draw, text, y, selected, color)


def paragraph(draw, text, y, color=WHITE):

    words = text.split()
    lines = []
    current = ""

    for word in words:

        candidate = f"{current} {word}".strip()

        if draw.textlength(
            candidate, font=BODY
        ) <= 900:

            current = candidate

        else:

            if current:
                lines.append(current)

            current = word

    if current:
        lines.append(current)

    for line in lines:

        selected = fitted_font(
            draw, line, 42, 900
        )

        centered(
            draw, line, y, selected, color
        )

        y += 62


def create_base():

    image = Image.new(
        "RGB", (WIDTH, HEIGHT), BG
    )

    draw = ImageDraw.Draw(image)

    centered(
        draw,
        "POWERSHELL ACADEMY",
        130, SMALL, CYAN
    )

    heading(
        draw,
        lesson["series"],
        210, WHITE, 52
    )

    centered(
        draw,
        f'EP {lesson["episode"]}',
        300, SMALL, CYAN
    )

    draw.line(
        (80, 380, 1000, 380),
        fill="#334155",
        width=3
    )

    centered(
        draw,
        "Practice Python Online",
        1630, SMALL, WHITE
    )

    heading(
        draw,
        lesson["website"],
        1690, CYAN, 32
    )

    return image, draw


def code_editor(draw, lines, highlight=-1):

    draw.rounded_rectangle(
        (70, 700, 1010, 1120),
        radius=30,
        fill="#1E293B"
    )

    for x, color in [
        (110, "#EF4444"),
        (145, "#FACC15"),
        (180, "#22C55E")
    ]:

        draw.ellipse(
            (x, 735, x + 20, 755),
            fill=color
        )

    draw.text(
        (750, 730),
        "main.py",
        font=SMALL,
        fill=MUTED
    )

    source = lesson["code"]

    longest = max(
        source, key=len, default=""
    )

    line_height = min(
        85, 300 // max(1, len(source))
    )

    code_font = fitted_font(
        draw,
        longest,
        min(46, int(line_height * 0.7)),
        780,
        mono=True
    )

    for index, line in enumerate(lines):

        y = 810 + index * line_height

        if index == highlight:

            draw.rounded_rectangle(
                (
                    90, y - 5,
                    990, y + line_height - 5
                ),
                radius=10,
                fill="#334155"
            )

        draw.text(
            (110, y),
            str(index + 1),
            font=font(min(28, line_height)),
            fill=MUTED
        )

        draw.text(
            (180, y),
            line,
            font=code_font,
            fill=GREEN if index == 0 else CYAN
        )


def terminal(draw, output=""):

    draw.rounded_rectangle(
        (70, 1180, 1010, 1450),
        radius=30,
        fill="#030712"
    )

    draw.text(
        (110, 1210),
        "TERMINAL OUTPUT",
        font=SMALL,
        fill=GREEN
    )

    lines = str(output).splitlines()

    line_height = min(
        55, 180 // max(1, len(lines))
    )

    for index, line in enumerate(lines):

        selected = fitted_font(
            draw,
            line,
            min(46, int(line_height * 0.8)),
            850,
            mono=True
        )

        draw.text(
            (110, 1270 + index * line_height),
            line,
            font=selected,
            fill=WHITE
        )


def typed_code(progress):

    source = lesson["code"]

    total = sum(
        len(line) + 3 for line in source
    )

    remaining = int(total * progress)

    visible = []

    for line in source:

        visible.append(
            line[:max(0, remaining)]
        )

        remaining -= len(line) + 3

    return visible


def render_frame(t):

    image, draw = create_base()

    scenes = lesson["scenes"]

    # Scene 1: Introduction
    if t < scenes[0]["end"]:

        heading(
            draw,
            lesson["topic"],
            600,
            size=70
        )

        paragraph(
            draw,
            lesson["hook"],
            850
        )

        heading(
            draw,
            f"Learn in {DURATION} seconds",
            1150,
            CYAN,
            52
        )

    # Scene 2: Concept explanation
    elif t < scenes[1]["end"]:

        heading(
            draw,
            lesson["concept_heading"],
            480
        )

        paragraph(
            draw,
            lesson["explanation"],
            650
        )

        draw.rounded_rectangle(
            (120, 900, 960, 1150),
            radius=30,
            fill="#1E40AF"
        )

        heading(
            draw,
            lesson["visual_value"],
            970,
            WHITE,
            70
        )

        heading(
            draw,
            lesson["visual_label"],
            1190,
            CYAN,
            52
        )

    # Scene 3: Animated code
    elif t < scenes[2]["end"]:

        heading(
            draw,
            "Let's write some code",
            490
        )

        start = scenes[2]["start"]
        end = scenes[2]["end"]

        progress = min(
            1.0,
            (t - start) / ((end - start) * 0.75)
        )

        code_editor(
            draw,
            typed_code(progress)
        )

        paragraph(
            draw,
            lesson["code_explanation"],
            1250
        )

    # Scene 4: Execution animation
    elif t < scenes[3]["end"]:

        heading(
            draw,
            "Run the code",
            490
        )

        start = scenes[3]["start"]
        end = scenes[3]["end"]

        progress = (t - start) / (end - start)

        highlight = min(
            len(lesson["code"]) - 1,
            int(progress * len(lesson["code"]))
        )

        code_editor(
            draw,
            lesson["code"],
            highlight
        )

        terminal(
            draw,
            lesson["output"]
            if progress >= 0.4 else ""
        )

    # Scene 5: Takeaway
    else:

        heading(
            draw,
            "Key Takeaway",
            520,
            size=70
        )

        paragraph(
            draw,
            lesson["takeaway"],
            750
        )

        heading(
            draw,
            "Try it yourself!",
            1100,
            CYAN
        )

        paragraph(
            draw,
            lesson["cta"],
            1250
        )

    # Progress bar
    draw.rectangle(
        (70, 1770, 1010, 1785),
        fill="#334155"
    )

    draw.rectangle(
        (
            70, 1770,
            70 + int(940 * t / DURATION),
            1785
        ),
        fill=CYAN
    )

    return image


# Start video rendering
print(
    f'Generating EP {lesson["episode"]}: '
    f'{lesson["topic"]}',
    flush=True
)

command = [
    "ffmpeg",
    "-y",
    "-f", "rawvideo",
    "-pix_fmt", "rgb24",
    "-s", f"{WIDTH}x{HEIGHT}",
    "-r", str(FPS),
    "-i", "-",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-crf", "23",
    "-pix_fmt", "yuv420p",
    "-movflags", "+faststart",
    "python_lesson.mp4"
]

process = subprocess.Popen(
    command,
    stdin=subprocess.PIPE
)

for frame_number in range(
    round(DURATION * FPS)
):

    t = frame_number / FPS

    frame = render_frame(t)

    process.stdin.write(
        frame.tobytes()
    )

    if frame_number % (FPS * 5) == 0:

        print(
            f"Rendering: {int(t)} seconds",
            flush=True
        )

process.stdin.close()

if process.wait() != 0:
    raise RuntimeError("FFmpeg rendering failed")

print(
    "Dynamic video generated successfully!",
    flush=True
)
