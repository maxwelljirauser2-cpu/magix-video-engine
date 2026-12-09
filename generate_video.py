
from PIL import Image, ImageDraw, ImageFont
import subprocess
import textwrap
from pathlib import Path

WIDTH = 1080
HEIGHT = 1920
FPS = 24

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

    return ImageFont.truetype(FONT_DIR + name, size)

TITLE = font(70, bold=True)
HEADING = font(52, bold=True)
BODY = font(42)
SMALL = font(32)
CODE = font(46, mono=True)

Path("frames").mkdir(exist_ok=True)

def centered(draw, text, y, selected_font, color):
    draw.text(
        (WIDTH // 2, y),
        text,
        font=selected_font,
        fill=color,
        anchor="mt"
    )

def paragraph(draw, text, y, color=WHITE):
    lines = textwrap.wrap(text, width=34)

    for line in lines:
        centered(draw, line, y, BODY, color)
        y += 65

def create_base():
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)

    centered(
        draw,
        "POWERSHELL ACADEMY",
        130,
        SMALL,
        CYAN
    )

    centered(
        draw,
        "Python Made Simple",
        210,
        HEADING,
        WHITE
    )

    centered(draw, "EP 001", 300, SMALL, CYAN)

    draw.line(
        (80, 380, 1000, 380),
        fill="#334155",
        width=3
    )

    centered(
        draw,
        "Practice Python Online",
        1630,
        SMALL,
        WHITE
    )

    centered(
        draw,
        "pylabs.powershellacademy.com",
        1690,
        SMALL,
        CYAN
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

    for index, line in enumerate(lines):
        y = 830 + index * 100

        if index == highlight:
            draw.rounded_rectangle(
                (90, y - 12, 990, y + 65),
                radius=10,
                fill="#334155"
            )

        draw.text(
            (120, y),
            str(index + 1),
            font=SMALL,
            fill=MUTED
        )

        draw.text(
            (190, y),
            line,
            font=CODE,
            fill=GREEN if index == 0 else CYAN
        )

def terminal(draw, output=""):

    draw.rounded_rectangle(
        (70, 1180, 1010, 1450),
        radius=30,
        fill="#030712"
    )

    draw.text(
        (110, 1220),
        "TERMINAL OUTPUT",
        font=SMALL,
        fill=GREEN
    )

    draw.text(
        (110, 1320),
        output,
        font=CODE,
        fill=WHITE
    )

def render_frame(t):

    image, draw = create_base()

    # Scene 1: Introduction
    if t < 4:

        centered(
            draw, "Python Variables",
            600, TITLE, YELLOW
        )

        paragraph(
            draw,
            "How does Python remember information?",
            850
        )

        centered(
            draw, "Learn in 45 seconds",
            1150, HEADING, CYAN
        )

    # Scene 2: Explanation
    elif t < 12:

        centered(
            draw, "What is a variable?",
            480, HEADING, YELLOW
        )

        paragraph(
            draw,
            "A variable gives a name to a value.",
            650
        )

        draw.rounded_rectangle(
            (300, 900, 780, 1150),
            radius=30,
            fill="#1E40AF"
        )

        centered(
            draw, '"Python"',
            970, TITLE, WHITE
        )

        centered(
            draw, "name",
            1190, HEADING, CYAN
        )

    # Scene 3: Animated code
    elif t < 25:

        centered(
            draw, "Let's write some code",
            490, HEADING, YELLOW
        )

        source = [
            'name = "Python"',
            'print(name)'
        ]

        elapsed = t - 12
        visible = int(elapsed * 4)

        first = source[0][:visible]

        second = source[1][
            :max(0, visible - len(source[0]) - 5)
        ]

        code_editor(draw, [first, second])

        paragraph(
            draw,
            "Assign a value, then print it.",
            1250
        )

    # Scene 4: Execution
    elif t < 35:

        centered(
            draw, "Run the code",
            490, HEADING, YELLOW
        )

        highlight = 0 if t < 28 else 1

        code_editor(
            draw,
            ['name = "Python"', 'print(name)'],
            highlight
        )

        terminal(
            draw,
            "Python" if t >= 29 else ""
        )

    # Scene 5: Takeaway
    else:

        centered(
            draw, "Key Takeaway",
            520, TITLE, YELLOW
        )

        paragraph(
            draw,
            "Variables give names to values so you can reuse them.",
            750
        )

        centered(
            draw, "Try it yourself!",
            1100, HEADING, CYAN
        )

        paragraph(
            draw,
            "Follow PowerShell Academy for the next lesson.",
            1250
        )

    # Animated progress bar
    draw.rectangle(
        (70, 1770, 1010, 1785),
        fill="#334155"
    )

    draw.rectangle(
        (70, 1770, 70 + int(940 * t / 45), 1785),
        fill=CYAN
    )

    return image

# Stream frames directly to FFmpeg
# Avoid saving hundreds of temporary PNG files.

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

for frame_number in range(45 * FPS):

    t = frame_number / FPS
    frame = render_frame(t)

    process.stdin.write(frame.tobytes())

    if frame_number % (FPS * 5) == 0:
        print(f"Rendering: {int(t)} seconds", flush=True)

process.stdin.close()

if process.wait() != 0:
    raise RuntimeError("FFmpeg rendering failed")

print("Animated Python video generated successfully!")
