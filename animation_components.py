
from manim import *
import textwrap

CYAN = "#38BDF8"
YELLOW = "#FFD343"
GREEN = "#86EFAC"
MUTED = "#94A3B8"
PANEL = "#1E293B"


class AnimationComponents:

    # =====================================
    # VARIABLE VISUALIZATION
    # =====================================

    def render_variable(self, scene, duration):

        self.clear_content(duration * 0.08)

        title = self.make_text(
            scene.get("title", "Variables"),
            60, CYAN, bold=True
        ).move_to(UP * 4)

        code = self.create_code_panel(
            scene["code"], UP * 2
        )

        box = RoundedRectangle(
            width=5.5,
            height=2.2,
            corner_radius=0.2,
            fill_color=PANEL,
            fill_opacity=1,
            stroke_color=CYAN
        ).move_to(DOWN * 0.8)

        value = self.make_text(
            scene["value"], 72, GREEN,
            max_width=4.8
        ).move_to(box)

        name = self.make_text(
            scene["variable"], 38, YELLOW
        ).next_to(box, DOWN, buff=0.3)

        self.play(
            Write(title),
            FadeIn(code),
            run_time=duration * 0.25
        )

        self.play(
            GrowFromCenter(box),
            FadeIn(name),
            run_time=duration * 0.20
        )

        self.play(
            FadeIn(value, shift=DOWN),
            run_time=duration * 0.25
        )

        self.play(
            Indicate(value, color=GREEN),
            run_time=duration * 0.15
        )

    # =====================================
    # COLLECTION VISUALIZATION
    # =====================================

    def render_collection(self, scene, duration):

        self.clear_content(duration * 0.08)

        title = self.make_text(
            scene.get("title", "Collection"),
            60, CYAN, bold=True
        ).move_to(UP * 4.8)

        self.code_panel = self.create_code_panel(
            scene["code"], UP * 2.8
        )

        self.collection_cells = []
        self.collection_values = []
        self.collection_indices = []
        self.active_index = None

        items = scene["items"]

        if not 1 <= len(items) <= 5:
            raise ValueError(
                "Collection requires 1 to 5 items"
            )

        cells = VGroup()

        for index, item in enumerate(items):

            box = RoundedRectangle(
                width=1.8,
                height=1.5,
                corner_radius=0.15,
                fill_color=PANEL,
                fill_opacity=1,
                stroke_color=CYAN
            )

            value = self.make_text(
                item, 50, WHITE,
                max_width=1.5
            ).move_to(box)

            label = self.make_text(
                index, 30, YELLOW
            ).next_to(box, UP, buff=0.25)

            cell = VGroup(box, value, label)

            cells.add(cell)

            self.collection_cells.append(box)
            self.collection_values.append(value)
            self.collection_indices.append(label)

        cells.arrange(
            RIGHT, buff=0.25
        )

        if cells.width > 7.5:
            cells.scale_to_fit_width(7.5)

        cells.move_to(DOWN * 0.5)

        self.play(
            Write(title),
            FadeIn(self.code_panel),
            run_time=duration * 0.25
        )

        self.play(
            LaggedStart(
                *[
                    GrowFromCenter(cell)
                    for cell in cells
                ],
                lag_ratio=0.3
            ),
            run_time=duration * 0.55
        )

    # =====================================
    # COLLECTION INDEX ACCESS
    # =====================================

    def render_index_access(self, scene, duration):

        index = int(scene["index"])

        if not hasattr(self, "collection_cells"):
            raise ValueError(
                "Collection scene must come first"
            )

        if not 0 <= index < len(
            self.collection_cells
        ):
            raise ValueError("Invalid index")

        new_code = self.create_code_panel(
            scene["code"], UP * 2.8
        )

        animations = [
            ReplacementTransform(
                self.code_panel, new_code
            )
        ]

        if self.output_panel is not None:
            animations.append(
                FadeOut(self.output_panel)
            )

        if self.active_index is not None:
            animations.append(
                self.collection_cells[
                    self.active_index
                ].animate.set_stroke(
                    CYAN, width=2
                )
            )

        self.play(
            *animations,
            run_time=duration * 0.20
        )

        self.code_panel = new_code

        selected = self.collection_cells[index]

        self.play(
            selected.animate.set_stroke(
                YELLOW, width=6
            ),
            Indicate(
                self.collection_indices[index],
                color=YELLOW
            ),
            run_time=duration * 0.25
        )

        self.output_panel = self.create_terminal(
            scene["output"]
        )

        background, label, value = self.output_panel

        self.play(
            FadeIn(background),
            FadeIn(label),
            run_time=duration * 0.15
        )

        self.play(
            TransformFromCopy(
                self.collection_values[index],
                value
            ),
            run_time=duration * 0.25
        )

        self.remove(background, label, value)
        self.add(self.output_panel)

        self.active_index = index

    # =====================================
    # CODE AND OUTPUT
    # =====================================

    def render_code_output(self, scene, duration):

        self.clear_content(duration * 0.08)

        title = self.make_text(
            scene.get("title", "Run the code"),
            55, CYAN, bold=True
        ).move_to(UP * 4.8)

        code = self.create_code_panel(
            scene["code"], UP * 2
        )

        terminal = self.create_terminal(
            scene["output"]
        ).move_to(DOWN * 2.5)

        arrow = Arrow(
            code.get_bottom(),
            terminal.get_top(),
            color=YELLOW,
            buff=0.3
        )

        self.play(
            Write(title),
            FadeIn(code),
            run_time=duration * 0.30
        )

        self.play(
            GrowArrow(arrow),
            run_time=duration * 0.20
        )

        self.play(
            FadeIn(terminal),
            run_time=duration * 0.30
        )

    # =====================================
    # LOOP VISUALIZATION
    # =====================================

    def render_loop(self, scene, duration):

        self.clear_content(duration * 0.08)

        title = self.make_text(
            scene.get("title", "Loop"),
            60, CYAN, bold=True
        ).move_to(UP * 4.8)

        code = self.create_code_panel(
            scene["code"], UP * 2.8
        )

        items = scene["items"]

        if not 1 <= len(items) <= 5:
            raise ValueError(
                "Loop requires 1 to 5 items"
            )

        cells = VGroup()
        boxes = []

        for item in items:

            box = RoundedRectangle(
                width=1.7,
                height=1.5,
                corner_radius=0.15,
                fill_color=PANEL,
                fill_opacity=1,
                stroke_color=CYAN
            )

            value = self.make_text(
                item, 48, WHITE,
                max_width=1.4
            ).move_to(box)

            cells.add(VGroup(box, value))
            boxes.append(box)

        cells.arrange(RIGHT, buff=0.25)

        if cells.width > 7.5:
            cells.scale_to_fit_width(7.5)

        cells.move_to(DOWN * 0.3)

        self.play(
            Write(title),
            FadeIn(code),
            FadeIn(cells),
            run_time=duration * 0.25
        )

        iteration_time = (
            duration * 0.60 / len(items)
        )

        current_label = None

        for index, item in enumerate(items):

            label = self.make_text(
                f'{scene.get("variable", "i")} = {item}',
                48, GREEN
            ).move_to(DOWN * 2.5)

            animations = [
                boxes[index].animate.set_stroke(
                    YELLOW, width=6
                )
            ]

            if index > 0:
                animations.append(
                    boxes[index - 1].animate
                    .set_stroke(CYAN, width=2)
                )

            if current_label is None:
                animations.append(FadeIn(label))
            else:
                animations.append(
                    ReplacementTransform(
                        current_label, label
                    )
                )

            self.play(
                *animations,
                run_time=iteration_time * 0.7
            )

            self.wait(iteration_time * 0.3)

            current_label = label

    # =====================================
    # QUIZ AND ANSWER REVEAL
    # =====================================

    def render_quiz(self, scene, duration):

        self.clear_content(duration * 0.08)

        heading = self.make_text(
            "Quick Quiz",
            58, YELLOW, bold=True
        ).move_to(UP * 4.8)

        question = self.make_text(
            textwrap.fill(
                scene["question"], width=28
            ),
            42, WHITE
        ).move_to(UP * 2.8)

        code = self.create_code_panel(
            scene["code"], ORIGIN
        )

        self.play(
            Write(heading),
            FadeIn(question),
            FadeIn(code),
            run_time=duration * 0.25
        )

        self.wait(duration * 0.30)

        answer = self.make_text(
            f'Answer: {scene["answer"]}',
            48, GREEN
        ).move_to(DOWN * 2.8)

        self.play(
            FadeIn(answer, shift=UP),
            run_time=duration * 0.20
        )

        self.play(
            Indicate(answer, color=GREEN),
            run_time=duration * 0.10
        )
