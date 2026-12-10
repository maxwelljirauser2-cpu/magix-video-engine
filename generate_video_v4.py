
from manim import *
from animation_components import AnimationComponents

import json
import textwrap

# ==========================================
# MAGIX VIDEO ENGINE V4.2
# ==========================================

config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9
config.frame_height = 16
config.frame_rate = 30
config.background_color = "#0B1426"

CYAN = "#38BDF8"
YELLOW = "#FFD343"
GREEN = "#86EFAC"
MUTED = "#94A3B8"
PANEL = "#1E293B"
DARK = "#030712"

FONT = "DejaVu Sans"
MONO = "DejaVu Sans Mono"


class MagixV4(AnimationComponents, Scene):

    # ==========================================
    # MAIN ENGINE
    # ==========================================

    def construct(self):

        with open(
            "storyboard.json",
            encoding="utf-8"
        ) as f:
            self.storyboard = json.load(f)

        with open(
            "v4_timeline.json",
            encoding="utf-8"
        ) as f:

            self.timeline = {
                item["id"]: item
                for item in json.load(f)
            }

        self.subtitle = None

        self.reset_state()
        self.create_layout()

        handlers = {

            # V4
            "hook": self.render_hook,
            "concept": self.render_concept,
            "key_value": self.render_key_value,
            "key_access": self.render_key_access,
            "cta": self.render_cta,

            # V4.1
            "variable": self.render_variable,
            "collection": self.render_collection,
            "index_access": self.render_index_access,
            "code_output": self.render_code_output,
            "loop": self.render_loop,
            "quiz": self.render_quiz,

            # V4.2
            "condition": self.render_condition,
            "function": self.render_function,
            "transform": self.render_transform,
            "comparison": self.render_comparison
        }

        scenes = self.storyboard["scenes"]

        if not scenes:
            raise ValueError("Storyboard is empty")

        ids = [scene["id"] for scene in scenes]

        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate scene IDs")

        for scene in scenes:

            if scene["type"] not in handlers:

                raise ValueError(
                    f"Unsupported scene type: "
                    f"{scene['type']}"
                )

            if scene["id"] not in self.timeline:

                raise ValueError(
                    f"Missing timeline: {scene['id']}"
                )

        print("=" * 50)
        print("MAGIX VIDEO ENGINE V4.2")
        print(f"Topic: {self.storyboard['topic']}")
        print(f"Scenes: {len(scenes)}")
        print(f"Components: {len(handlers)}")
        print("=" * 50)

        for scene in scenes:

            scene_type = scene["type"]
            timing = self.timeline[scene["id"]]

            print(
                f"Rendering {scene['id']} "
                f"({scene_type})"
            )

            self.wait_until(timing["start"])

            self.show_subtitle(scene["narration"])

            duration = timing["duration"]

            handlers[scene_type](
                scene,
                duration
            )

            self.wait_until(
                timing["speech_end"]
            )

            if self.subtitle is not None:

                self.remove(self.subtitle)
                self.subtitle = None

            self.wait_until(timing["end"])

            drift = self.time - timing["end"]

            if drift > 0.10:

                print(
                    f"WARNING: Timing drift "
                    f"{drift:.3f}s"
                )

        print("Magix V4.2 rendering completed.")

    # ==========================================
    # STATE MANAGEMENT
    # ==========================================

    def reset_state(self):

        self.dictionary = {}
        self.rows = {}
        self.active_key = None
        self.dictionary_variable = None

        self.collection_cells = []
        self.collection_values = []
        self.collection_indices = []
        self.collection_items = []
        self.active_index = None

        self.code_panel = None
        self.output_panel = None

    def clear_content(self, duration=0.3):

        objects = [
            mob
            for mob in list(self.mobjects)
            if mob is not self.brand
            and mob is not self.subtitle_panel
            and mob is not self.subtitle
        ]

        if objects:

            self.play(
                *[
                    FadeOut(mob)
                    for mob in objects
                ],
                run_time=max(
                    duration,
                    1 / config.frame_rate
                )
            )

        self.reset_state()

    # ==========================================
    # COMMON LAYOUT
    # ==========================================

    def create_layout(self):

        self.brand = self.make_text(
            self.storyboard.get(
                "brand",
                "PowerShell Academy"
            ).upper(),
            24,
            CYAN
        ).move_to(UP * 6.8)

        self.subtitle_panel = RoundedRectangle(
            width=8.1,
            height=1.2,
            corner_radius=0.15,
            fill_color="#060D19",
            fill_opacity=0.95,
            stroke_width=0
        ).move_to(DOWN * 6.1)

        self.subtitle_panel.set_z_index(90)

        self.add(
            self.brand,
            self.subtitle_panel
        )

    # ==========================================
    # TEXT UTILITIES
    # ==========================================

    def make_text(
        self,
        value,
        size=40,
        color=WHITE,
        max_width=7.5,
        mono=False,
        bold=False
    ):

        value = str(value)

        if not value.strip():
            value = "\u00a0"

        obj = Text(
            value,
            font=MONO if mono else FONT,
            font_size=size,
            color=color,
            weight=BOLD if bold else NORMAL,
            disable_ligatures=mono
        )

        if obj.width > max_width:
            obj.scale_to_fit_width(max_width)

        return obj

    # ==========================================
    # AUDIO SYNCHRONIZATION
    # ==========================================

    def wait_until(self, target):

        remaining = target - self.time

        if remaining >= 1 / config.frame_rate:

            self.wait(remaining)

    # ==========================================
    # SUBTITLE ENGINE
    # ==========================================

    def show_subtitle(self, narration):

        if self.subtitle is not None:
            self.remove(self.subtitle)

        wrapped = textwrap.fill(
            narration,
            width=48
        )

        self.subtitle = self.make_text(
            wrapped,
            23,
            WHITE,
            max_width=7.5
        )

        if self.subtitle.height > 0.95:

            self.subtitle.scale_to_fit_height(
                0.95
            )

        self.subtitle.move_to(
            self.subtitle_panel.get_center()
        )

        self.subtitle.set_z_index(100)

        self.add(self.subtitle)

    # ==========================================
    # CODE EDITOR
    # ==========================================

    def create_code_panel(self, code, position):

        if isinstance(code, str):
            code = code.splitlines()

        if not code:
            code = [" "]

        code_text = "\n".join(
            str(line)
            for line in code
        ).expandtabs(4)

        lines = self.make_text(
            code_text,
            32,
            GREEN,
            max_width=6.8,
            mono=True
        )

        if lines.height > 1.7:

            lines.scale_to_fit_height(1.7)

        height = max(
            1.4,
            lines.height + 0.95
        )

        background = RoundedRectangle(
            width=7.7,
            height=height,
            corner_radius=0.18,
            fill_color=PANEL,
            fill_opacity=1,
            stroke_color="#475569",
            stroke_width=1.5
        )

        label = self.make_text(
            "PYTHON",
            19,
            MUTED
        ).move_to(
            background.get_top()
            + DOWN * 0.27
            + LEFT * 3
        )

        lines.move_to(
            background.get_center()
            + DOWN * 0.17
        )

        lines.align_to(
            background,
            LEFT
        ).shift(RIGHT * 0.35)

        return VGroup(
            background,
            label,
            lines
        ).move_to(position)

    # ==========================================
    # TERMINAL OUTPUT
    # ==========================================

    def create_terminal(self, output):

        value = self.make_text(
            str(output),
            48,
            GREEN,
            max_width=6.8,
            mono=True
        )

        if value.height > 1.65:

            value.scale_to_fit_height(1.65)

        terminal_height = max(
            1.75,
            value.height + 0.85
        )

        background = RoundedRectangle(
            width=7.5,
            height=terminal_height,
            corner_radius=0.18,
            fill_color=DARK,
            fill_opacity=1,
            stroke_color=MUTED,
            stroke_width=1.5
        )

        label = self.make_text(
            "TERMINAL OUTPUT",
            20,
            MUTED
        ).move_to(
            background.get_top()
            + DOWN * 0.3
        )

        value.move_to(
            background.get_center()
            + DOWN * 0.18
        )

        return VGroup(
            background,
            label,
            value
        ).move_to(DOWN * 4)

    # ==========================================
    # HOOK
    # ==========================================

    def render_hook(self, scene, duration):

        self.clear_content(duration * 0.08)

        title = self.make_text(
            scene["title"],
            76,
            WHITE,
            bold=True
        ).move_to(UP * 2.8)

        subtitle = self.make_text(
            textwrap.fill(
                scene.get("subtitle", ""),
                25
            ),
            42,
            YELLOW
        ).move_to(UP * 0.7)

        line = Line(
            LEFT * 2.5,
            RIGHT * 2.5,
            color=CYAN,
            stroke_width=5
        ).move_to(DOWN * 0.5)

        self.play(
            Write(title),
            run_time=duration * 0.30
        )

        self.play(
            FadeIn(subtitle, shift=UP),
            Create(line),
            run_time=duration * 0.30
        )

        self.play(
            Indicate(
                subtitle,
                color=YELLOW
            ),
            run_time=duration * 0.20
        )

    # ==========================================
    # CONCEPT
    # ==========================================

    def render_concept(self, scene, duration):

        self.clear_content(duration * 0.10)

        title = self.make_text(
            scene["title"],
            65,
            CYAN,
            bold=True
        ).move_to(UP * 3.6)

        description = self.make_text(
            textwrap.fill(
                scene["description"],
                width=27
            ),
            43
        ).move_to(UP * 1.5)

        self.play(
            Write(title),
            run_time=duration * 0.25
        )

        self.play(
            FadeIn(description, shift=UP),
            run_time=duration * 0.35
        )

    # ==========================================
    # KEY VALUE MAPPING
    # ==========================================

    def render_key_value(self, scene, duration):

        self.clear_content(duration * 0.08)

        self.dictionary_variable = scene.get(
            "variable",
            "Dictionary"
        )

        self.dictionary = {
            str(item["key"]): item["value"]
            for item in scene["items"]
        }

        if not self.dictionary:

            raise ValueError(
                "Dictionary must contain items"
            )

        heading = self.make_text(
            self.dictionary_variable,
            50,
            CYAN,
            bold=True
        ).move_to(UP * 4.8)

        self.code_panel = self.create_code_panel(
            scene["code"],
            UP * 2.9
        )

        self.play(
            FadeIn(heading),
            FadeIn(self.code_panel, shift=UP),
            run_time=duration * 0.25
        )

        rows = VGroup()

        for key, value in self.dictionary.items():

            key_box = RoundedRectangle(
                width=2.8,
                height=1.05,
                corner_radius=0.15,
                fill_color=PANEL,
                fill_opacity=1,
                stroke_color=CYAN
            )

            key_text = self.make_text(
                key,
                40,
                YELLOW,
                max_width=2.4
            ).move_to(key_box)

            value_box = RoundedRectangle(
                width=2.8,
                height=1.05,
                corner_radius=0.15,
                fill_color="#164E63",
                fill_opacity=1,
                stroke_color=GREEN
            )

            value_text = self.make_text(
                value,
                40,
                WHITE,
                max_width=2.4
            ).move_to(value_box)

            left = VGroup(
                key_box,
                key_text
            ).move_to(LEFT * 2.1)

            right = VGroup(
                value_box,
                value_text
            ).move_to(RIGHT * 2.1)

            arrow = Arrow(
                left.get_right(),
                right.get_left(),
                buff=0.12,
                color=YELLOW,
                stroke_width=4
            )

            row = VGroup(
                left,
                arrow,
                right
            )

            rows.add(row)

            self.rows[key] = {
                "key_box": key_box,
                "key_text": key_text,
                "value_box": value_box,
                "value_text": value_text,
                "arrow": arrow
            }

        rows.arrange(
            DOWN,
            buff=0.35
        ).move_to(DOWN * 0.5)

        if rows.height > 3.6:

            rows.scale_to_fit_height(3.6)

        self.play(
            LaggedStart(
                *[
                    FadeIn(row, shift=RIGHT)
                    for row in rows
                ],
                lag_ratio=0.3
            ),
            run_time=duration * 0.50
        )

    # ==========================================
    # DICTIONARY KEY ACCESS
    # ==========================================

    def render_key_access(self, scene, duration):

        key = str(scene["key"])

        if key not in self.rows:

            raise ValueError(
                f"Key not found: {key}"
            )

        if scene.get(
            "variable",
            self.dictionary_variable
        ) != self.dictionary_variable:

            raise ValueError(
                "Dictionary variable mismatch"
            )

        if str(self.dictionary[key]) != str(
            scene["output"]
        ):

            raise ValueError(
                f"Incorrect dictionary output: {key}"
            )

        new_code = self.create_code_panel(
            scene["code"],
            UP * 2.9
        )

        animations = []

        if self.code_panel is not None:

            animations.append(
                ReplacementTransform(
                    self.code_panel,
                    new_code
                )
            )

        else:

            animations.append(
                FadeIn(new_code)
            )

        if self.output_panel is not None:

            animations.append(
                FadeOut(self.output_panel)
            )

            self.output_panel = None

        if self.active_key is not None:

            previous = self.rows[
                self.active_key
            ]

            animations.append(
                previous["key_box"].animate
                .set_stroke(CYAN, width=2)
            )

            animations.append(
                previous["value_box"].animate
                .set_stroke(GREEN, width=2)
            )

        self.play(
            *animations,
            run_time=duration * 0.20
        )

        self.code_panel = new_code

        selected = self.rows[key]

        self.play(
            selected["key_box"].animate
            .set_stroke(YELLOW, width=6),

            Indicate(
                selected["key_text"],
                color=YELLOW
            ),

            run_time=duration * 0.20
        )

        self.play(
            selected["value_box"].animate
            .set_stroke(YELLOW, width=6),

            Indicate(
                selected["arrow"],
                color=YELLOW
            ),

            run_time=duration * 0.20
        )

        self.output_panel = self.create_terminal(
            scene["output"]
        )

        background = self.output_panel[0]
        label = self.output_panel[1]
        value = self.output_panel[2]

        self.play(
            FadeIn(background),
            FadeIn(label),
            run_time=duration * 0.10
        )

        self.play(
            TransformFromCopy(
                selected["value_text"],
                value
            ),
            run_time=duration * 0.20
        )

        self.remove(
            background,
            label,
            value
        )

        self.add(self.output_panel)

        self.active_key = key

    # ==========================================
    # CALL TO ACTION
    # ==========================================

    def render_cta(self, scene, duration):

        self.clear_content(duration * 0.12)

        title = self.make_text(
            textwrap.fill(
                scene["title"],
                width=22
            ),
            68,
            WHITE,
            bold=True
        ).move_to(UP * 2.6)

        subtitle = self.make_text(
            scene.get("subtitle", ""),
            40,
            YELLOW
        ).move_to(UP * 0.3)

        website = self.make_text(
            self.storyboard["website"],
            29,
            CYAN
        )

        button = RoundedRectangle(
            width=7.5,
            height=1.25,
            corner_radius=0.25,
            fill_color="#164E63",
            fill_opacity=1,
            stroke_color=CYAN
        )

        website.move_to(button)

        link = VGroup(
            button,
            website
        ).move_to(DOWN * 2)

        self.play(
            Write(title),
            run_time=duration * 0.25
        )

        self.play(
            FadeIn(subtitle, shift=UP),
            run_time=duration * 0.20
        )

        self.play(
            GrowFromCenter(link),
            run_time=duration * 0.20
        )

        self.play(
            Indicate(link, color=CYAN),
            run_time=duration * 0.10
        )
