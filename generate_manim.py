
from manim import *
import json
import textwrap

# Video configuration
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


class PythonLists(Scene):

    def construct(self):

        with open("manim_timeline.json", encoding="utf-8") as f:
            timeline = {
                item["id"]: item
                for item in json.load(f)
            }

        self.subtitle = None
        self.segment_end = 0

        # Minimal branding
        brand = Text(
            "POWERSHELL ACADEMY",
            font_size=24,
            color=CYAN
        ).move_to(UP * 6.8)

        self.add(brand)

        # Reserved subtitle area
        subtitle_panel = RoundedRectangle(
            width=8.2,
            height=1.25,
            corner_radius=0.15,
            fill_color="#060D19",
            fill_opacity=0.95,
            stroke_width=0
        ).move_to(DOWN * 6.3)

        self.add(subtitle_panel)

        # ---------------------------------
        # Timing and subtitle helpers
        # ---------------------------------

        def begin(segment_id):

            segment = timeline[segment_id]

            if self.subtitle is not None:
                self.remove(self.subtitle)

            remaining = (
                segment["start"] - self.time
            )

            if remaining > 1 / 30:
                self.wait(remaining)

            wrapped = textwrap.fill(
                segment["text"],
                width=46
            )

            self.subtitle = Text(
                wrapped,
                font_size=25,
                line_spacing=1.1,
                color=WHITE
            )

            if self.subtitle.width > 7.6:
                self.subtitle.scale_to_fit_width(7.6)

            if self.subtitle.height > 1:
                self.subtitle.scale_to_fit_height(1)

            self.subtitle.move_to(
                subtitle_panel.get_center()
            )

            self.subtitle.set_z_index(100)

            self.add(self.subtitle)

            self.segment_end = segment["end"]

            return segment["duration"]

        def finish():

            remaining = (
                self.segment_end - self.time
            )

            if remaining > 1 / 30:
                self.wait(remaining)

        # ---------------------------------
        # 1. Opening hook
        # ---------------------------------

        duration = begin("hook")

        title = Text(
            "Python Lists",
            font_size=76,
            weight=BOLD
        ).move_to(UP * 4.8)

        hook = Text(
            "Too many variables?",
            font_size=42
        ).move_to(UP * 3.5)

        variables = VGroup(*[
            Text(value, font_size=48)
            for value in [
                "a = 10",
                "b = 20",
                "c = 30"
            ]
        ]).arrange(DOWN, buff=0.6)

        self.play(
            Write(title),
            run_time=duration * 0.25
        )

        self.play(
            FadeIn(hook, shift=UP),
            run_time=duration * 0.15
        )

        self.play(
            LaggedStart(
                *[
                    FadeIn(v, shift=RIGHT)
                    for v in variables
                ],
                lag_ratio=0.3
            ),
            run_time=duration * 0.45
        )

        finish()

        # ---------------------------------
        # 2. Transform variables into list
        # ---------------------------------

        duration = begin("transform")

        better = Text(
            "Use a list instead!",
            font_size=42,
            color=YELLOW
        ).move_to(UP * 3.5)

        list_code = Text(
            "numbers = [10, 20, 30]",
            font="DejaVu Sans Mono",
            font_size=36,
            color=GREEN
        ).move_to(UP * 1.5)

        self.wait(duration * 0.30)

        self.play(
            ReplacementTransform(hook, better),
            ReplacementTransform(
                variables, list_code
            ),
            run_time=duration * 0.55
        )

        finish()

        # ---------------------------------
        # 3. Visualize list elements
        # ---------------------------------

        duration = begin("elements")

        boxes = VGroup()
        values = VGroup()

        for number in [10, 20, 30]:

            box = RoundedRectangle(
                width=2.15,
                height=1.65,
                corner_radius=0.2,
                color=CYAN,
                fill_color=PANEL,
                fill_opacity=1
            )

            value = Text(
                str(number),
                font_size=65
            ).move_to(box)

            boxes.add(box)
            values.add(value)

        cells = VGroup(*[
            VGroup(boxes[i], values[i])
            for i in range(3)
        ])

        cells.arrange(
            RIGHT, buff=0.3
        ).move_to(DOWN * 0.7)

        self.play(
            LaggedStart(
                *[
                    GrowFromCenter(cell)
                    for cell in cells
                ],
                lag_ratio=0.25
            ),
            run_time=duration * 0.75
        )

        finish()

        # ---------------------------------
        # 4. Explain indexing
        # ---------------------------------

        duration = begin("indices")

        indices = VGroup()

        for i, cell in enumerate(cells):

            label = Text(
                str(i),
                font_size=38,
                color=YELLOW
            ).next_to(cell, UP, buff=0.3)

            indices.add(label)

        explanation = Text(
            "Indexing starts at zero",
            font_size=38,
            color=YELLOW
        ).move_to(DOWN * 2.8)

        self.play(
            LaggedStart(
                *[
                    FadeIn(label, shift=DOWN)
                    for label in indices
                ],
                lag_ratio=0.3
            ),
            run_time=duration * 0.40
        )

        self.play(
            Write(explanation),
            Indicate(indices[0], color=YELLOW),
            run_time=duration * 0.40
        )

        finish()

        # ---------------------------------
        # 5. Access the first element
        # ---------------------------------

        duration = begin("access_first")

        access_code = Text(
            "print(numbers[0])",
            font="DejaVu Sans Mono",
            font_size=44
        ).move_to(UP * 1.5)

        self.play(
            ReplacementTransform(
                list_code, access_code
            ),
            FadeOut(better),
            FadeOut(explanation),
            run_time=duration * 0.40
        )

        arrow = Arrow(
            access_code.get_bottom(),
            indices[0].get_top(),
            color=YELLOW,
            buff=0.15
        )

        self.play(
            GrowArrow(arrow),
            boxes[0].animate.set_fill(
                "#164E63", opacity=1
            ).set_stroke(YELLOW, width=5),
            Indicate(indices[0], color=YELLOW),
            run_time=duration * 0.45
        )

        finish()

        # ---------------------------------
        # 6. Animate first output
        # ---------------------------------

        duration = begin("output_first")

        terminal = RoundedRectangle(
            width=7.2,
            height=2.1,
            corner_radius=0.2,
            color=MUTED,
            fill_color="#030712",
            fill_opacity=1
        ).move_to(DOWN * 3.6)

        terminal_label = Text(
            "TERMINAL OUTPUT",
            font_size=22,
            color=MUTED
        ).move_to(
            terminal.get_top() + DOWN * 0.35
        )

        result = Text(
            "10",
            font_size=68,
            color=GREEN
        ).move_to(
            terminal.get_center() + DOWN * 0.2
        )

        self.play(
            FadeIn(terminal),
            FadeIn(terminal_label),
            run_time=duration * 0.35
        )

        self.wait(duration * 0.15)

        self.play(
            TransformFromCopy(
                values[0], result
            ),
            run_time=duration * 0.40
        )

        finish()

        # ---------------------------------
        # 7. Access the second element
        # ---------------------------------

        duration = begin("access_second")

        next_code = Text(
            "print(numbers[1])",
            font="DejaVu Sans Mono",
            font_size=44
        ).move_to(access_code)

        next_arrow = Arrow(
            next_code.get_bottom(),
            indices[1].get_top(),
            color=YELLOW,
            buff=0.15
        )

        self.play(
            ReplacementTransform(
                access_code, next_code
            ),
            ReplacementTransform(
                arrow, next_arrow
            ),
            boxes[0].animate.set_fill(
                PANEL, opacity=1
            ).set_stroke(CYAN, width=2),
            boxes[1].animate.set_fill(
                "#164E63", opacity=1
            ).set_stroke(YELLOW, width=5),
            FadeOut(result),
            run_time=duration * 0.70
        )

        finish()

        # ---------------------------------
        # 8. Animate second output
        # ---------------------------------

        duration = begin("output_second")

        next_result = Text(
            "20",
            font_size=68,
            color=GREEN
        ).move_to(
            terminal.get_center() + DOWN * 0.2
        )

        self.wait(duration * 0.25)

        self.play(
            TransformFromCopy(
                values[1], next_result
            ),
            run_time=duration * 0.55
        )

        finish()

        # ---------------------------------
        # 9. Closing CTA
        # ---------------------------------

        duration = begin("takeaway")

        self.play(
            *[
                FadeOut(mob)
                for mob in list(self.mobjects)
                if mob is not brand
                and mob is not subtitle_panel
                and mob is not self.subtitle
            ],
            run_time=duration * 0.15
        )

        takeaway = Text(
            "One list.\nMultiple values.",
            font_size=65,
            line_spacing=1.3
        ).move_to(UP * 2)

        cta = Text(
            "Learn Python by doing.",
            font_size=42,
            color=YELLOW
        )

        website = Text(
            "pylabs.powershellacademy.com",
            font_size=29,
            color=CYAN
        ).move_to(DOWN * 1.5)

        self.play(
            Write(takeaway),
            run_time=duration * 0.35
        )

        self.play(
            FadeIn(cta, shift=UP),
            run_time=duration * 0.20
        )

        self.play(
            FadeIn(website),
            run_time=duration * 0.15
        )

        finish()
