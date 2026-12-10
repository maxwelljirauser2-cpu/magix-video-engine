
from manim import *
import textwrap

CYAN = "#38BDF8"
YELLOW = "#FFD343"
GREEN = "#86EFAC"
MUTED = "#94A3B8"
PANEL = "#1E293B"
DARK = "#030712"


class AnimationComponents:

    # ==========================================
    # V4.1 - VARIABLE
    # ==========================================

    def render_variable(self, scene, duration):

        self.clear_content(duration * 0.08)

        title = self.make_text(
            scene.get("title", "Python Variables"),
            55, CYAN, bold=True
        ).move_to(UP * 4.8)

        code = self.create_code_panel(
            scene["code"], UP * 2.8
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
            scene["value"],
            65, WHITE,
            max_width=4.8
        ).move_to(box)

        variable = self.make_text(
            scene["variable"],
            40, YELLOW
        ).next_to(box, DOWN, buff=0.35)

        self.play(
            Write(title),
            FadeIn(code),
            run_time=duration * 0.25
        )

        self.play(
            GrowFromCenter(box),
            FadeIn(variable),
            run_time=duration * 0.25
        )

        self.play(
            FadeIn(value),
            run_time=duration * 0.20
        )

        self.play(
            Indicate(value, color=GREEN),
            run_time=duration * 0.12
        )

    # ==========================================
    # V4.1 - COLLECTION
    # ==========================================

    def render_collection(self, scene, duration):

        self.clear_content(duration * 0.08)

        items = scene["items"]

        if not 1 <= len(items) <= 5:
            raise ValueError(
                "Collections must contain 1 to 5 items"
            )

        title = self.make_text(
            scene.get("title", "Python Collection"),
            55, CYAN, bold=True
        ).move_to(UP * 4.8)

        self.code_panel = self.create_code_panel(
            scene["code"], UP * 2.8
        )

        self.collection_cells = []
        self.collection_values = []
        self.collection_indices = []
        self.collection_items = list(items)
        self.active_index = None

        cells = VGroup()

        for index, item in enumerate(items):

            box = RoundedRectangle(
                width=1.9,
                height=1.6,
                corner_radius=0.15,
                fill_color=PANEL,
                fill_opacity=1,
                stroke_color=CYAN
            )

            value = self.make_text(
                item,
                45, WHITE,
                max_width=1.55
            ).move_to(box)

            index_label = self.make_text(
                index,
                27, YELLOW
            ).next_to(box, UP, buff=0.22)

            cell = VGroup(
                box,
                value,
                index_label
            )

            cells.add(cell)

            self.collection_cells.append(box)
            self.collection_values.append(value)
            self.collection_indices.append(index_label)

        cells.arrange(
            RIGHT, buff=0.25
        ).move_to(DOWN * 0.5)

        if cells.width > 7.5:
            cells.scale_to_fit_width(7.5)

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
                lag_ratio=0.25
            ),
            run_time=duration * 0.45
        )

    # ==========================================
    # V4.1 - INDEX ACCESS
    # ==========================================

    def render_index_access(self, scene, duration):

        index = int(scene["index"])

        if not self.collection_cells:
            raise ValueError(
                "Index access requires a collection scene"
            )

        if not 0 <= index < len(self.collection_cells):
            raise ValueError(
                f"Invalid collection index: {index}"
            )

        new_code = self.create_code_panel(
            scene["code"], UP * 2.8
        )

        animations = []

        if self.code_panel is not None:

            animations.append(
                ReplacementTransform(
                    self.code_panel, new_code
                )
            )

        else:
            animations.append(FadeIn(new_code))

        if self.output_panel is not None:

            animations.append(
                FadeOut(self.output_panel)
            )

            self.output_panel = None

        if self.active_index is not None:

            previous = self.active_index

            animations.append(
                self.collection_cells[previous]
                .animate.set_stroke(CYAN, width=2)
            )

            animations.append(
                self.collection_indices[previous]
                .animate.set_color(YELLOW)
            )

        self.play(
            *animations,
            run_time=duration * 0.20
        )

        self.code_panel = new_code

        self.play(
            self.collection_cells[index]
            .animate.set_stroke(YELLOW, width=6),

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

    # ==========================================
    # V4.1 - CODE OUTPUT
    # ==========================================

    def render_code_output(self, scene, duration):

        self.clear_content(duration * 0.08)

        title = self.make_text(
            scene.get("title", "Python Output"),
            55, CYAN, bold=True
        ).move_to(UP * 4.8)

        self.code_panel = self.create_code_panel(
            scene["code"], UP * 2
        )

        self.output_panel = self.create_terminal(
            scene["output"]
        ).move_to(DOWN * 2.5)

        arrow = Arrow(
            self.code_panel.get_bottom(),
            self.output_panel.get_top(),
            color=YELLOW,
            buff=0.25
        )

        self.play(
            Write(title),
            FadeIn(self.code_panel),
            run_time=duration * 0.25
        )

        self.play(
            GrowArrow(arrow),
            run_time=duration * 0.20
        )

        self.play(
            FadeIn(self.output_panel),
            run_time=duration * 0.25
        )

        self.play(
            Indicate(
                self.output_panel[2],
                color=GREEN
            ),
            run_time=duration * 0.12
        )

    # ==========================================
    # V4.1 - LOOP
    # ==========================================

    def render_loop(self, scene, duration):

        self.clear_content(duration * 0.08)

        items = scene["items"]
        variable = scene.get("variable", "item")

        if not 1 <= len(items) <= 5:
            raise ValueError(
                "Loop visualization requires 1 to 5 items"
            )

        title = self.make_text(
            scene.get("title", "Python Loops"),
            55, CYAN, bold=True
        ).move_to(UP * 4.8)

        code = self.create_code_panel(
            scene["code"], UP * 2.8
        )

        cells = VGroup()
        boxes = []

        for item in items:

            box = RoundedRectangle(
                width=1.9,
                height=1.6,
                corner_radius=0.15,
                fill_color=PANEL,
                fill_opacity=1,
                stroke_color=CYAN
            )

            value = self.make_text(
                item, 45, WHITE,
                max_width=1.55
            ).move_to(box)

            cells.add(VGroup(box, value))
            boxes.append(box)

        cells.arrange(
            RIGHT, buff=0.25
        ).move_to(DOWN * 0.3)

        if cells.width > 7.5:
            cells.scale_to_fit_width(7.5)

        self.play(
            Write(title),
            FadeIn(code),
            run_time=duration * 0.15
        )

        self.play(
            FadeIn(cells),
            run_time=duration * 0.10
        )

        current = None
        previous = None

        iteration_time = (
            duration * 0.60 / len(items)
        )

        for index, item in enumerate(items):

            new_label = self.make_text(
                f"{variable} = {item}",
                45, GREEN,
                mono=True
            ).move_to(DOWN * 2.5)

            animations = [
                boxes[index].animate.set_stroke(
                    YELLOW, width=6
                )
            ]

            if previous is not None:

                animations.append(
                    boxes[previous]
                    .animate.set_stroke(CYAN, width=2)
                )

            if current is None:
                animations.append(FadeIn(new_label))
            else:
                animations.append(
                    ReplacementTransform(
                        current, new_label
                    )
                )

            self.play(
                *animations,
                run_time=iteration_time * 0.70
            )

            self.wait(iteration_time * 0.30)

            current = new_label
            previous = index

    # ==========================================
    # V4.1 - QUIZ
    # ==========================================

    def render_quiz(self, scene, duration):

        self.clear_content(duration * 0.08)

        title = self.make_text(
            "QUICK QUIZ",
            55, YELLOW, bold=True
        ).move_to(UP * 4.8)

        question = self.make_text(
            textwrap.fill(
                scene["question"], 28
            ),
            42, WHITE
        ).move_to(UP * 2.8)

        code = self.create_code_panel(
            scene["code"], ORIGIN
        )

        answer = self.make_text(
            f"Answer: {scene['answer']}",
            48, GREEN,
            bold=True
        ).move_to(DOWN * 2.8)

        self.play(
            Write(title),
            FadeIn(question),
            run_time=duration * 0.20
        )

        self.play(
            FadeIn(code),
            run_time=duration * 0.15
        )

        self.wait(duration * 0.30)

        self.play(
            GrowFromCenter(answer),
            run_time=duration * 0.17
        )

    # ==========================================
    # V4.2 - CONDITION
    # ==========================================

    def render_condition(self, scene, duration):

        self.clear_content(duration * 0.08)

        if not isinstance(scene["result"], bool):
            raise ValueError(
                "Condition result must be boolean"
            )

        title = self.make_text(
            scene.get("title", "Decision Making"),
            55, CYAN, bold=True
        ).move_to(UP * 4.8)

        code = self.create_code_panel(
            scene["code"], UP * 2.8
        )

        diamond = Polygon(
            UP * 0.85,
            RIGHT * 2.1,
            DOWN * 0.85,
            LEFT * 2.1,
            color=YELLOW,
            fill_color=PANEL,
            fill_opacity=1
        )

        condition = self.make_text(
            scene["condition"],
            32, WHITE,
            max_width=2.8
        ).move_to(diamond)

        decision = VGroup(diamond, condition)

        branches = []

        for label, output, position in [
            ("TRUE", scene["true_output"], LEFT * 2),
            ("FALSE", scene["false_output"], RIGHT * 2)
        ]:

            box = RoundedRectangle(
                width=3.4,
                height=1.5,
                corner_radius=0.15,
                fill_color=PANEL,
                fill_opacity=1,
                stroke_color=MUTED
            ).move_to(position + DOWN * 3.2)

            branch_label = self.make_text(
                label, 24, YELLOW
            ).move_to(
                box.get_center() + UP * 0.35
            )

            value = self.make_text(
                output, 32, WHITE,
                max_width=2.9
            ).move_to(
                box.get_center() + DOWN * 0.2
            )

            arrow = Arrow(
                diamond.get_bottom(),
                box.get_top(),
                color=MUTED,
                buff=0.15
            )

            branches.append(
                VGroup(
                    box, branch_label,
                    value, arrow
                )
            )

        self.play(
            Write(title),
            FadeIn(code),
            run_time=duration * 0.20
        )

        self.play(
            GrowFromCenter(decision),
            run_time=duration * 0.15
        )

        self.play(
            *[
                FadeIn(branch)
                for branch in branches
            ],
            run_time=duration * 0.20
        )

        selected = 0 if scene["result"] else 1
        rejected = 1 - selected

        self.play(
            branches[selected][0]
            .animate.set_stroke(GREEN, width=6),

            branches[selected][3]
            .animate.set_color(GREEN),

            branches[rejected]
            .animate.set_opacity(0.25),

            run_time=duration * 0.20
        )

        self.play(
            Indicate(
                branches[selected][2],
                color=GREEN
            ),
            run_time=duration * 0.10
        )

    # ==========================================
    # V4.2 - FUNCTION
    # ==========================================

    def render_function(self, scene, duration):

        self.clear_content(duration * 0.08)

        title = self.make_text(
            scene.get("title", "Python Functions"),
            55, CYAN, bold=True
        ).move_to(UP * 4.8)

        code = self.create_code_panel(
            scene["code"], UP * 2.8
        )

        def make_block(label, value, position, color):

            box = RoundedRectangle(
                width=6.2,
                height=1.15,
                corner_radius=0.18,
                fill_color=PANEL,
                fill_opacity=1,
                stroke_color=color
            ).move_to(position)

            heading = self.make_text(
                label, 20, color
            ).move_to(
                box.get_center() + UP * 0.32
            )

            content = self.make_text(
                value, 34, WHITE,
                max_width=5.6
            ).move_to(
                box.get_center() + DOWN * 0.15
            )

            return VGroup(box, heading, content)

        input_block = make_block(
            "INPUT",
            scene["input"],
            UP * 0.35,
            CYAN
        )

        process_block = make_block(
            "FUNCTION",
            scene["process"],
            DOWN * 1.55,
            YELLOW
        )

        output_block = make_block(
            "RETURN VALUE",
            scene["output"],
            DOWN * 3.45,
            GREEN
        )

        arrow1 = Arrow(
            input_block.get_bottom(),
            process_block.get_top(),
            color=CYAN,
            buff=0.1
        )

        arrow2 = Arrow(
            process_block.get_bottom(),
            output_block.get_top(),
            color=GREEN,
            buff=0.1
        )

        self.play(
            Write(title),
            FadeIn(code),
            run_time=duration * 0.20
        )

        self.play(
            GrowFromCenter(input_block),
            run_time=duration * 0.15
        )

        self.play(
            GrowArrow(arrow1),
            FadeIn(process_block),
            run_time=duration * 0.20
        )

        self.play(
            GrowArrow(arrow2),
            FadeIn(output_block),
            run_time=duration * 0.20
        )

        self.play(
            Indicate(output_block, color=GREEN),
            run_time=duration * 0.10
        )

    # ==========================================
    # V4.2 - TRANSFORMATION
    # ==========================================

    def render_transform(self, scene, duration):

        self.clear_content(duration * 0.08)

        title = self.make_text(
            scene.get("title", "Transformation"),
            55, CYAN, bold=True
        ).move_to(UP * 4.8)

        code = self.create_code_panel(
            scene["code"], UP * 2.8
        )

        def make_value(value, datatype, color):

            box = RoundedRectangle(
                width=5.8,
                height=2.0,
                corner_radius=0.2,
                fill_color=PANEL,
                fill_opacity=1,
                stroke_color=color
            )

            content = self.make_text(
                value, 65, WHITE,
                max_width=5
            ).move_to(
                box.get_center() + UP * 0.2
            )

            label = self.make_text(
                datatype, 30, color
            ).move_to(
                box.get_center() + DOWN * 0.6
            )

            return VGroup(box, content, label)

        before = make_value(
            scene["before"],
            scene["before_type"],
            CYAN
        ).move_to(ORIGIN)

        after = make_value(
            scene["after"],
            scene["after_type"],
            GREEN
        ).move_to(ORIGIN)

        operation = self.make_text(
            scene["operation"],
            42, YELLOW
        ).move_to(DOWN * 2.4)

        self.play(
            Write(title),
            FadeIn(code),
            run_time=duration * 0.20
        )

        self.play(
            GrowFromCenter(before),
            run_time=duration * 0.20
        )

        self.play(
            FadeIn(operation),
            run_time=duration * 0.15
        )

        self.play(
            ReplacementTransform(before, after),
            run_time=duration * 0.25
        )

        self.play(
            Indicate(after, color=GREEN),
            run_time=duration * 0.10
        )

    # ==========================================
    # V4.2 - COMPARISON
    # ==========================================

    def render_comparison(self, scene, duration):

        self.clear_content(duration * 0.08)

        title = self.make_text(
            scene["title"],
            55, CYAN, bold=True
        ).move_to(UP * 4.8)

        def make_card(data, color, position):

            box = RoundedRectangle(
                width=3.7,
                height=5.2,
                corner_radius=0.2,
                fill_color=PANEL,
                fill_opacity=1,
                stroke_color=color
            ).move_to(position)

            heading = self.make_text(
                data["title"],
                36, color,
                max_width=3.2,
                bold=True
            ).move_to(
                box.get_top() + DOWN * 0.6
            )

            points = VGroup()

            for point in data["points"]:

                item = self.make_text(
                    textwrap.fill(str(point), 18),
                    26, WHITE,
                    max_width=3.0
                )

                points.add(item)

            points.arrange(DOWN, buff=0.4)

            if points.height > 3.4:
                points.scale_to_fit_height(3.4)

            points.move_to(
                box.get_center() + DOWN * 0.3
            )

            return VGroup(box, heading, points)

        left = make_card(
            scene["left"],
            CYAN,
            LEFT * 2
        )

        right = make_card(
            scene["right"],
            GREEN,
            RIGHT * 2
        )

        self.play(
            Write(title),
            run_time=duration * 0.20
        )

        self.play(
            FadeIn(left, shift=RIGHT * 0.3),
            run_time=duration * 0.25
        )

        self.play(
            FadeIn(right, shift=LEFT * 0.3),
            run_time=duration * 0.25
        )

        takeaway = self.make_text(
            textwrap.fill(
                scene.get("takeaway", ""), 32
            ),
            30, YELLOW
        ).move_to(DOWN * 3.7)

        self.play(
            FadeIn(takeaway),
            run_time=duration * 0.15
        )
