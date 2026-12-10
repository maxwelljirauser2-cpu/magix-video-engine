
from manim import *

# Vertical video configuration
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

        # Minimal branding
        brand = Text(
            "POWERSHELL ACADEMY",
            font_size=24,
            color=CYAN
        ).move_to(UP * 6.8)

        self.add(brand)

        # 1. Hook
        title = Text(
            "Python Lists",
            font_size=76,
            weight=BOLD
        ).move_to(UP * 4.8)

        hook = Text(
            "Still using separate variables?",
            font_size=35
        ).move_to(UP * 3.5)

        variables = VGroup(*[
            Text(value, font_size=48)
            for value in [
                "a = 10",
                "b = 20",
                "c = 30"
            ]
        ]).arrange(DOWN, buff=0.6)

        self.play(Write(title))
        self.play(FadeIn(hook, shift=UP))

        self.play(
            LaggedStart(
                *[FadeIn(v, shift=RIGHT)
                  for v in variables],
                lag_ratio=0.3
            )
        )

        self.wait(1)

        # 2. Transform variables into a list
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

        self.play(
            ReplacementTransform(hook, better),
            ReplacementTransform(
                variables, list_code
            )
        )

        # 3. Visualize list elements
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
                *[GrowFromCenter(cell)
                  for cell in cells],
                lag_ratio=0.25
            )
        )

        self.wait(0.8)

        # 4. Explain indexing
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
                *[FadeIn(label, shift=DOWN)
                  for label in indices],
                lag_ratio=0.3
            ),
            Write(explanation)
        )

        self.wait(1)

        # 5. Access the first element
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
            FadeOut(explanation)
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
            Indicate(indices[0], color=YELLOW)
        )

        # 6. Animated output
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
            FadeIn(terminal_label)
        )

        self.play(
            TransformFromCopy(
                values[0], result
            ),
            run_time=1.2
        )

        self.wait(1)

        # 7. Access the second element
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
            ).set_stroke(YELLOW, width=5)
        )

        next_result = Text(
            "20",
            font_size=68,
            color=GREEN
        ).move_to(result)

        self.play(
            FadeOut(result),
            TransformFromCopy(
                values[1], next_result
            )
        )

        self.wait(1.5)

        # 8. Closing CTA
        self.play(
            *[
                FadeOut(mob)
                for mob in list(self.mobjects)
                if mob is not brand
            ]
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

        self.play(Write(takeaway))
        self.play(FadeIn(cta, shift=UP))
        self.play(FadeIn(website))

        self.wait(2)
