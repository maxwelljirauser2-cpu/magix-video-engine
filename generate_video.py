
import ast
import io
import json
import math
import keyword
import tokenize
import subprocess

from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


lesson = json.loads(
    Path("lesson.json").read_text(encoding="utf-8")
)

WIDTH = 1080
HEIGHT = 1920
FPS = 24
SCENES = lesson["scenes"]
DURATION = SCENES[-1]["end"]

BG = "#0B1426"
PANEL = "#17253A"
WHITE = "#F8FAFC"
CYAN = "#38BDF8"
YELLOW = "#FFD343"
GREEN = "#86EFAC"
PURPLE = "#C084FC"
MUTED = "#94A3B8"
BORDER = "#334155"

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


@lru_cache(maxsize=256)
def font(size, bold=False, mono=False):
    if mono:
        name = "DejaVuSansMono.ttf"
    elif bold:
        name = "DejaVuSans-Bold.ttf"
    else:
        name = "DejaVuSans.ttf"

    return ImageFont.truetype(
        FONT_DIR + name, max(12, int(size))
    )


def clamp(value):
    return max(0.0, min(1.0, value))


def ease(value):
    value = clamp(value)
    return value * value * (3 - 2 * value)


def fitted_font(draw, text, size, max_width,
                bold=False, mono=False):

    text = str(text)

    while size > 12:
        selected = font(size, bold, mono)

        if draw.textlength(
            text, font=selected
        ) <= max_width:
            return selected

        size -= 2

    return font(12, bold, mono)


def centered(draw, text, y, selected_font, color):
    draw.text(
        (WIDTH // 2, int(y)),
        str(text),
        font=selected_font,
        fill=color,
        anchor="mt"
    )


def heading(draw, text, y, color=WHITE, size=60):
    selected = fitted_font(
        draw, text, size, 920, bold=True
    )
    centered(draw, text, y, selected, color)


def paragraph(draw, text, y, color=WHITE,
              size=42, max_width=880):

    selected = font(size)
    lines = []
    current = ""

    for word in str(text).split():
        candidate = f"{current} {word}".strip()

        if draw.textlength(
            candidate, font=selected
        ) <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    for line in lines:
        line_font = fitted_font(
            draw, line, size, max_width
        )

        centered(
            draw, line, y, line_font, color
        )

        y += int(size * 1.45)

    return y


def pill(draw, text, y, color=CYAN):
    selected = font(29, bold=True)
    width = int(
        draw.textlength(text, font=selected)
    ) + 70

    left = (WIDTH - width) // 2

    draw.rounded_rectangle(
        (left, y, left + width, y + 62),
        radius=31,
        fill=color
    )

    centered(draw, text, y + 15, selected, BG)


def create_base():

    image = Image.new(
        "RGB", (WIDTH, HEIGHT), BG
    )

    draw = ImageDraw.Draw(image)

    # Decorative background
    draw.ellipse(
        (-350, 300, 1430, 2080),
        fill="#0E1C30"
    )

    draw.ellipse(
        (100, 430, 980, 1450),
        fill="#102139"
    )

    centered(
        draw,
        "POWERSHELL ACADEMY",
        125,
        font(30, bold=True),
        CYAN
    )

    heading(
        draw, lesson["series"],
        205, WHITE, 46
    )

    pill(
        draw,
        f'EP {lesson["episode"]}',
        280
    )

    draw.line(
        (80, 380, 1000, 380),
        fill=BORDER,
        width=2
    )

    centered(
        draw,
        "LEARN. PRACTICE. MASTER.",
        1590,
        font(25, bold=True),
        MUTED
    )

    heading(
        draw,
        lesson["website"],
        1650,
        CYAN,
        32
    )

    return image, draw


# -----------------------------------
# AI-controlled visual configuration
# -----------------------------------

visual = lesson.get("visual", {})

if not isinstance(visual, dict):
    visual = {}


def get_visual_items():

    items = visual.get("items")

    if isinstance(items, list) and items:
        return items[:5]

    # Automatically recognize existing
    # list and tuple representations.
    try:
        value = ast.literal_eval(
            str(lesson.get("visual_value", ""))
        )

        if isinstance(value, (list, tuple)):
            return list(value)[:5]

    except (ValueError, SyntaxError):
        pass

    return []


VISUAL_ITEMS = get_visual_items()


def list_diagram(draw, progress, y=900):

    items = VISUAL_ITEMS

    if not items:
        return

    count = len(items)
    gap = 18
    width = min(
        240,
        (900 - gap * (count - 1)) // count
    )

    total_width = (
        width * count + gap * (count - 1)
    )

    start_x = (WIDTH - total_width) // 2

    try:
        highlight = int(
            visual.get("highlight_index", 0)
        )
    except (TypeError, ValueError):
        highlight = 0

    highlight = max(
        0, min(count - 1, highlight)
    )

    for index, item in enumerate(items):

        reveal = ease(
            progress * 3 - index * 0.25
        )

        if reveal <= 0:
            continue

        x = start_x + index * (width + gap)
        top = int(y + 60 * (1 - reveal))

        active = (
            index == highlight
            and progress >= 0.6
        )

        draw.text(
            (x + width // 2, top - 45),
            f"Index {index}",
            font=font(27),
            fill=MUTED,
            anchor="mt"
        )

        draw.rounded_rectangle(
            (x, top, x + width, top + 180),
            radius=24,
            fill="#164E63" if active else PANEL,
            outline=CYAN if active else BORDER,
            width=4 if active else 2
        )

        value_font = fitted_font(
            draw, str(item),
            64, width - 25,
            bold=True
        )

        draw.text(
            (x + width // 2, top + 90),
            str(item),
            font=value_font,
            fill=WHITE,
            anchor="mm"
        )

        if active:

            center_x = x + width // 2

            draw.line(
                (center_x, top + 250,
                 center_x, top + 195),
                fill=CYAN,
                width=5
            )

            draw.polygon(
                [
                    (center_x, top + 190),
                    (center_x - 12, top + 210),
                    (center_x + 12, top + 210)
                ],
                fill=CYAN
            )

    if progress >= 0.6:
        heading(
            draw,
            visual.get(
                "caption",
                f"Selected index: {highlight}"
            ),
            y + 290,
            CYAN,
            38
        )


def value_card(draw, progress):

    offset = int(70 * (1 - ease(progress)))

    draw.rounded_rectangle(
        (100, 900 + offset,
         980, 1170 + offset),
        radius=36,
        fill=PANEL,
        outline=CYAN,
        width=3
    )

    heading(
        draw,
        lesson["visual_value"],
        990 + offset,
        YELLOW,
        76
    )

    heading(
        draw,
        lesson["visual_label"],
        1230 + offset,
        CYAN,
        44
    )


def concept_visual(draw, progress):

    layout = visual.get("type", "auto")

    if layout in ("auto", "list", "array") \
            and VISUAL_ITEMS:

        list_diagram(draw, progress)

    else:
        value_card(draw, progress)


# -----------------------------------
# Python syntax highlighting
# -----------------------------------

BUILTINS = {
    "print", "len", "range", "input",
    "int", "str", "float", "list",
    "dict", "set", "tuple", "sum",
    "min", "max", "enumerate", "type",
    "sorted", "bool", "open", "zip"
}


@lru_cache(maxsize=256)
def syntax_colors(line):

    colors = [WHITE] * len(line)

    try:
        tokens = tokenize.generate_tokens(
            io.StringIO(line).readline
        )

        for token in tokens:

            start = token.start[1]
            end = token.end[1]
            color = WHITE

            if token.type == tokenize.STRING:
                color = GREEN

            elif token.type == tokenize.NUMBER:
                color = YELLOW

            elif token.type == tokenize.COMMENT:
                color = MUTED

            elif token.type == tokenize.OP:
                color = CYAN

            elif token.type == tokenize.NAME:

                if keyword.iskeyword(token.string):
                    color = PURPLE

                elif token.string in BUILTINS:
                    color = CYAN

            for index in range(
                start, min(end, len(line))
            ):
                colors[index] = color

    except (
        tokenize.TokenError,
        IndentationError,
        SyntaxError
    ):
        pass

    return tuple(colors)


def draw_syntax_line(draw, x, y,
                     visible, source, selected):

    colors = syntax_colors(source)
    position = x

    # Group adjacent characters of the same
    # color to reduce drawing operations.
    start = 0

    while start < len(visible):

        color = colors[start] \
            if start < len(colors) else WHITE

        end = start + 1

        while end < len(visible):
            next_color = colors[end] \
                if end < len(colors) else WHITE

            if next_color != color:
                break

            end += 1

        segment = visible[start:end]

        draw.text(
            (position, y),
            segment,
            font=selected,
            fill=color
        )

        position += draw.textlength(
            segment, font=selected
        )

        start = end

    return position


def code_editor(draw, lines,
                highlight=-1, cursor=False):

    draw.rounded_rectangle(
        (65, 650, 1015, 1110),
        radius=30,
        fill="#111827",
        outline=BORDER,
        width=2
    )

    draw.rounded_rectangle(
        (66, 651, 1014, 730),
        radius=28,
        fill=PANEL
    )

    for x, color in [
        (110, "#EF4444"),
        (145, "#FACC15"),
        (180, "#22C55E")
    ]:
        draw.ellipse(
            (x, 680, x + 20, 700),
            fill=color
        )

    draw.text(
        (960, 675),
        "main.py",
        font=font(28),
        fill=MUTED,
        anchor="rt"
    )

    source = lesson["code"]

    longest = max(
        source, key=len, default=""
    )

    line_height = min(
        72, 320 // max(1, len(source))
    )

    selected = fitted_font(
        draw,
        longest,
        min(43, int(line_height * 0.72)),
        790,
        mono=True
    )

    active_line = max(
        (i for i, line in enumerate(lines)
         if line),
        default=0
    )

    for index, line in enumerate(lines):

        y = 770 + index * line_height

        if index == highlight:
            draw.rounded_rectangle(
                (85, y - 5,
                 995, y + line_height - 5),
                radius=10,
                fill="#164E63"
            )

        draw.text(
            (105, y),
            str(index + 1),
            font=font(
                min(27, line_height)
            ),
            fill=MUTED
        )

        position = draw_syntax_line(
            draw, 165, y,
            line, source[index], selected
        )

        if cursor and index == active_line:
            draw.rectangle(
                (
                    int(position + 3),
                    y + 4,
                    int(position + 6),
                    y + selected.size
                ),
                fill=CYAN
            )


def typed_code(progress):

    source = lesson["code"]

    total = sum(
        len(line) + 3 for line in source
    )

    remaining = int(total * clamp(progress))
    visible = []

    for line in source:
        visible.append(
            line[:max(0, remaining)]
        )
        remaining -= len(line) + 3

    return visible


# -----------------------------------
# Animated terminal
# -----------------------------------

def terminal(draw, progress):

    draw.rounded_rectangle(
        (65, 1150, 1015, 1500),
        radius=30,
        fill="#030712",
        outline=BORDER,
        width=2
    )

    draw.text(
        (105, 1180),
        "TERMINAL",
        font=font(28, bold=True),
        fill=GREEN
    )

    command = "$ python main.py"

    command_progress = clamp(
        progress / 0.25
    )

    draw.text(
        (105, 1235),
        command[:int(
            len(command) * command_progress
        )],
        font=font(32, mono=True),
        fill=MUTED
    )

    if progress >= 0.35:

        output = str(lesson["output"])

        reveal = clamp(
            (progress - 0.35) / 0.35
        )

        visible = output[
            :int(len(output) * reveal)
        ]

        lines = visible.splitlines()

        line_height = min(
            52,
            170 // max(1, len(lines))
        )

        for index, line in enumerate(lines):

            selected = fitted_font(
                draw, line,
                min(46, int(line_height * 0.8)),
                850, mono=True
            )

            draw.text(
                (105, 1300 + index * line_height),
                line,
                font=selected,
                fill=GREEN
            )


# -----------------------------------
# Scene rendering
# -----------------------------------

def render_scene(index, t):

    image, draw = create_base()

    scene = SCENES[index]

    progress = clamp(
        (t - scene["start"]) /
        max(0.01, scene["end"] - scene["start"])
    )

    offset = int(
        45 * (1 - ease(progress * 5))
    )

    # Scene 1: Introduction
    if index == 0:

        heading(
            draw,
            lesson["topic"],
            580 + offset,
            WHITE,
            86
        )

        if VISUAL_ITEMS:
            list_diagram(
                draw,
                progress * 1.5,
                y=790
            )

            paragraph(
                draw,
                lesson["hook"],
                1190,
                WHITE,
                40
            )

        else:
            paragraph(
                draw,
                lesson["hook"],
                850 + offset,
                WHITE,
                46
            )

        pill(
            draw,
            f"{int(DURATION)} SECOND LESSON",
            1420,
            YELLOW
        )

    # Scene 2: Concept
    elif index == 1:

        heading(
            draw,
            lesson["concept_heading"],
            470 + offset,
            WHITE,
            65
        )

        paragraph(
            draw,
            lesson["explanation"],
            620,
            WHITE,
            40
        )

        concept_visual(
            draw, progress
        )

    # Scene 3: Code typing
    elif index == 2:

        heading(
            draw,
            "Let's write code",
            470 + offset,
            WHITE,
            65
        )

        typing = clamp(
            progress / 0.75
        )

        code_editor(
            draw,
            typed_code(typing),
            cursor=(
                typing < 1
                and int(t * 2) % 2 == 0
            )
        )

        paragraph(
            draw,
            lesson["code_explanation"],
            1240,
            WHITE,
            40
        )

    # Scene 4: Execution
    elif index == 3:

        heading(
            draw,
            "Run the code",
            470 + offset,
            WHITE,
            65
        )

        highlight = min(
            len(lesson["code"]) - 1,
            int(progress * len(lesson["code"]))
        )

        code_editor(
            draw,
            lesson["code"],
            highlight=highlight
        )

        terminal(draw, progress)

    # Scene 5: Takeaway
    else:

        pill(
            draw,
            "KEY TAKEAWAY",
            500,
            YELLOW
        )

        paragraph(
            draw,
            lesson["takeaway"],
            700 + offset,
            WHITE,
            52
        )

        draw.rounded_rectangle(
            (85, 1050, 995, 1470),
            radius=35,
            fill=PANEL,
            outline=CYAN,
            width=2
        )

        heading(
            draw,
            "Try it yourself!",
            1120,
            CYAN,
            58
        )

        paragraph(
            draw,
            lesson["cta"],
            1250,
            WHITE,
            36,
            max_width=820
        )

    return image


def render_frame(t):

    index = len(SCENES) - 1

    for i, scene in enumerate(SCENES):
        if t < scene["end"]:
            index = i
            break

    image = render_scene(index, t)

    # Short crossfade between scenes.
    transition = 0.30
    elapsed = t - SCENES[index]["start"]

    if index > 0 and elapsed < transition:

        previous = render_scene(
            index - 1,
            SCENES[index - 1]["end"] - 0.001
        )

        image = Image.blend(
            previous,
            image,
            ease(elapsed / transition)
        )

    draw = ImageDraw.Draw(image)

    # Overall video progress.
    draw.rounded_rectangle(
        (70, 1770, 1010, 1784),
        radius=7,
        fill=BORDER
    )

    progress_width = int(
        940 * clamp(t / DURATION)
    )

    if progress_width > 0:

        draw.rounded_rectangle(
            (70, 1770,
             70 + progress_width, 1784),
            radius=7,
            fill=CYAN
        )

    return image


# -----------------------------------
# FFmpeg rendering
# -----------------------------------

def main():

    print(
        f'Generating V2 EP {lesson["episode"]}: '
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

    try:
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

    finally:
        process.stdin.close()

    if process.wait() != 0:
        raise RuntimeError(
            "FFmpeg rendering failed"
        )

    print(
        "Magix Video Engine V2 completed!",
        flush=True
    )


if __name__ == "__main__":
    main()
