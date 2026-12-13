from manim import *


class ByteLevelBPE(Scene):
    _FADE_IN_DURATION = 3.0

    _INITIAL_VOCABULARY = """{
    "00": 0,
    ...
    "20": 32,  // Space
    ...
    "28": 40,  // (
    "29": 41,  // )
    ...
    "2B": 43,  // +
    ...
    "31": 49,  // 1
    ...
    "3A": 58,  // :
    ...
    "3D": 61,  // =
    ...
    "49": 73,  // I
    ...
    "61": 97,  // a
    ...
    "66": 102, // f
    ...
    "6C": 108, // l
    ...
    "6E": 110, // n
    ...
    "74": 116, // t
    ...
    "76": 118, // v
    ...
    "78": 120, // x
    ...
    "87": 135, // Arrow - second byte
    ...
    "92": 146, // Arrow - third byte
    ...
    "E2": 226, // Arrow - first byte
    ...
    "FF": 255
    }"""

    def construct(self):
        self.scene_initialisation()
        self.play_iteration0()

    def scene_initialisation(self):
        grid = TokenizationScene.create_grid()
        self.add(grid)
        self.title = TokenizationScene.create_title("Byte-level BPE")
        self.add(self.title)

    def play_iteration0(self):
        self.input_sample = TokenizationScene.create_input_sample()
        self.play_animation(
            FadeIn(self.input_sample),
            self._FADE_IN_DURATION
        )
        self.change_title("Iteration 0")
        self.wait(2)
        self.vocabulary = TokenizationScene.create_vocabulary(
            self._INITIAL_VOCABULARY
        )

        self.play_animation(
            FadeIn(self.vocabulary),
            self._FADE_IN_DURATION
        )

        subtitle = TokenizationScene.create_subtitle("UTF-8 Encoding")

        subtitle.next_to(
            self.input_sample,
            DOWN,
            buff=0.5,
            aligned_edge=LEFT
        )

        self.play_animation(
            FadeIn(subtitle),
            self._FADE_IN_DURATION
        )

        self.character_row, self.byte_row = self.play_utf8_row(
            "val f = ",
            subtitle
        )

        self.second_character_row, self.second_byte_row = self.play_utf8_row(
            "(x: Int) ",
            self.character_row
        )

        self.third_character_row, self.third_byte_row = self.play_utf8_row(
            "⇒",
            self.second_character_row.copy().shift(RIGHT * 0.7)
        )

        self.fourth_character_row, self.fourth_byte_row = self.play_utf8_row(
            " x + 1",
            self.third_character_row.copy().align_to(
                self.second_character_row, LEFT
            )
        )

    def play_animation(self, animation, duration=1.0):
        self.play(
            animation,
            run_time=duration
        )
    def change_title(self, text: str):
        new_title = TokenizationScene.create_title(text)

        self.play_animation(
            Transform(self.title, new_title),
            duration=1.0
        )

    def play_utf8_row(self, text: str, anchor: Mobject) -> tuple[VGroup, VGroup]:
        character_row = TokenizationScene.create_character_row(text)

        character_row.next_to(
            anchor,
            DOWN,
            buff=0.5,
            aligned_edge=LEFT
        )

        self.play_animation(
            FadeIn(character_row),
            self._FADE_IN_DURATION
        )

        self.wait(2)

        expanded_row = TokenizationScene.create_character_row(
            text,
            expanded=True
        )

        expanded_row.move_to(
            character_row,
            aligned_edge=LEFT
        )

        self.play_animation(
            Transform(character_row, expanded_row),
            duration=2.0
        )

        self.wait(2)

        byte_row = TokenizationScene.create_byte_row(
            text,
            character_row
        )

        self.play_animation(
            FadeIn(byte_row),
            self._FADE_IN_DURATION
        )

        self.wait(2)

        return character_row, byte_row


class TokenizationScene:

    @staticmethod
    def create_grid():
        grid = NumberPlane(
            background_line_style={"stroke_opacity": 0.2},
            axis_config={"stroke_opacity": 0.0},
        )

        return grid

    @staticmethod
    def create_title(text: str) -> Text:
        title = Text(text, font_size=36)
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

    @staticmethod
    def create_vocabulary(vocabulary: str) -> VGroup:
        header = Text(
            "Vocabulary",
            font_size=24
        )

        content = Text(
            vocabulary,
            font="Monospace",
            font_size=18
        )

        vocabulary_group = VGroup(
            header,
            content
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)

        if vocabulary_group.height > 6:
            vocabulary_group.scale_to_fit_height(6)

        vocabulary_group.to_corner(UR, buff=0.4)
        vocabulary_group.shift(DOWN * 0.8)

        return vocabulary_group

    @staticmethod
    def create_character_row(text: str, expanded: bool = False) -> VGroup:
        characters = VGroup()

        for character in text:
            character_to_display = (
                CharacterElements.space_character(hidden=not expanded)
                if character == " "
                else CharacterElements.character(character)
            )

            characters.add(character_to_display)

        characters.arrange(
            RIGHT,
            buff=0.35 if expanded else 0.02
        )

        return characters

    @staticmethod
    def create_byte_row(text: str, character_row: VGroup) -> VGroup:
        byte_values = VGroup()

        for character, character_object in zip(text, character_row):
            byte_value = CharacterElements.byte_value(character)

            byte_value.next_to(
                character_object,
                UP,
                buff=0.15
            )

            byte_values.add(byte_value)

        return byte_values

    @staticmethod
    def create_subtitle(text: str) -> Text:
        return Text(
            text,
            font_size=24,
            color=BLUE
        )

class CharacterElements:

    @staticmethod
    def space_character(hidden: bool) -> Text:
        return CharacterElements.hidden_space() if hidden else CharacterElements.character("[ ]")

    @staticmethod
    def character(character: str) -> Text:
        return Text(
            character,
            font="Monospace",
            font_size=24
        )

    @staticmethod
    def hidden_space() -> Text:
        return Text(
            "M",
            font="Monospace",
            font_size=24
        ).set_opacity(0)

    @staticmethod
    def byte_value(character: str) -> Text:
        return Text(
            character.encode("utf-8").hex(" ").upper(),
            font="Monospace",
            font_size=20,
            color=YELLOW
        )