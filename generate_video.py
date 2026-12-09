
from PIL import Image, ImageDraw, ImageFont
import subprocess

WIDTH = 1080
HEIGHT = 1920

image = Image.new("RGB", (WIDTH, HEIGHT), "#0B1426")
draw = ImageDraw.Draw(image)

font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
bold_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
mono_path = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

title_font = ImageFont.truetype(bold_path, 76)
heading_font = ImageFont.truetype(bold_path, 48)
body_font = ImageFont.truetype(font_path, 40)
code_font = ImageFont.truetype(mono_path, 48)

def centered(text, y, font, color):
    draw.text(
        (WIDTH // 2, y),
        text,
        font=font,
        fill=color,
        anchor="mt"
    )

centered("POWERSHELL ACADEMY", 150, heading_font, "#38BDF8")
centered("Python Made Simple", 280, title_font, "white")
centered("EP 001", 400, heading_font, "#38BDF8")
centered("Python Variables", 530, title_font, "#FFD343")

centered("Variables give names to values.", 690, body_font, "white")

# Code editor
draw.rounded_rectangle(
    (70, 830, 1010, 1190),
    radius=35,
    fill="#1E293B"
)

draw.text((110, 870), "main.py", font=body_font, fill="#94A3B8")
draw.text((110, 980), 'name = "Python"', font=code_font, fill="#86EFAC")
draw.text((110, 1070), "print(name)", font=code_font, fill="#7DD3FC")

# Terminal output
draw.rounded_rectangle(
    (70, 1250, 1010, 1490),
    radius=35,
    fill="#030712"
)

draw.text((110, 1290), "OUTPUT", font=heading_font, fill="#4ADE80")
draw.text((110, 1380), "Python", font=code_font, fill="white")

centered("Learn Python Every Day", 1610, heading_font, "white")
centered("pylabs.powershellacademy.com", 1720, body_font, "#38BDF8")

image.save("lesson.png")

# Convert image into a 15-second MP4
subprocess.run([
    "ffmpeg",
    "-y",
    "-loop", "1",
    "-i", "lesson.png",
    "-t", "15",
    "-c:v", "libx264",
    "-preset", "fast",
    "-pix_fmt", "yuv420p",
    "-r", "30",
    "-movflags", "+faststart",
    "python_lesson.mp4"
], check=True)

print("Video generated successfully!")
