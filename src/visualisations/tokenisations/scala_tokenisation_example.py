from manim import *


class ByteLevelBPE(Scene):
    _FADE_IN_DURATION = 3.0

    def construct(self):
        self.play_iteration0()

    def scene_initialisation(self):
        grid = TokenizationScene.create_grid()
        self.add(grid)
        self.title = TokenizationScene.create_title()
        self.add(self.title)

    def play_iteration0(self):
        self.input_sample = TokenizationScene.create_input_sample()
        self.play_animation(
            FadeIn(self.input_sample),
            self._FADE_IN_DURATION
        )
        self.wait(2)

    def play_animation(self, animation, duration=1.0):
        self.play(
            animation,
            run_time=duration
        )


class TokenizationScene:

    @staticmethod
    def create_grid():
        grid = NumberPlane(
            background_line_style={"stroke_opacity": 0.2},
            axis_config={"stroke_opacity": 0.0},
        )

        return grid

    @staticmethod
    def create_title() -> Text:
        title = Text("Byte-level BPE", font_size=36)
        title.to_edge(UP, buff=0.3)
        return title

    @staticmethod
    def create_input_sample() -> VGroup:
        code = Text(
            "val f = (x: Int) ⇒ x + 1",
            font="Monospace",
            font_size=24
        )

        comment = Text(
            "// The arrow is a special Unicode character, not =>",
            font="Monospace",
            font_size=16,
            color=GRAY
        )

        arrow_details = Text(
            "Character:    ⇒\n"
            "Unicode:      U+21D2\n"
            "Hexadecimal:  E2   87   92\n"
            "Decimal:      226  135  146",
            font="Monospace",
            font_size=20
        )

        input_sample = VGroup(
            code,
            comment,
            arrow_details
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)

        input_sample.to_corner(UL, buff=0.4)
        input_sample.shift(DOWN * 0.8)
        return input_sample
