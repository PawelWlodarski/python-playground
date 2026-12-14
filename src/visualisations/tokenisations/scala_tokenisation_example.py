from manim import *
from dataclasses import dataclass
from collections.abc import Callable


@dataclass(frozen=True)
class IterationData:
    number: int
    pair_frequencies: str
    description: str
    selected_pair: str
    frequency: int
    vocabulary: str
    merge_rules: str
    merged_sequence: str
    merged_token: str

@dataclass(frozen=True)
class Iteration:
    data: IterationData
    prepare_strategy: Callable[[], None]
    pair_frequency_strategy: Callable[[str], None]
    merge_rules_strategy: Callable[[str], None]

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


    _ITERATION1_PAIR_FREQUENCIES = """Byte pair    Frequency    Characters
        ------------------------------------
        76 61        1            v a
        61 6C        1            a l
        6C 20        1            l [space]
        ...
        29 20        1            ) [space]
        20 E2        1            [space] + arrow first byte
        E2 87        1            Arrow bytes 1 and 2
        87 92        1            Arrow bytes 2 and 3
        92 20        1            Arrow third byte + [space]
        20 78        1            [space] x
        ...
        20 2B        1            [space] +
        2B 20        1            + [space]
        20 31        1            [space] 1"""

    _ITERATION1_VOCABULARY = """{
    ...
    "FF": 255,
    "E287": 256
    }"""

    _ITERATION2_PAIR_FREQUENCIES = """Token pair    Frequency
    -----------------------
    76 61         1
    61 6C         1
    6C 20         1
    ...
    29 20         1
    20 E287       1  // New pair
    E287 92       1  // New pair
    92 20         1
    20 78         1
    ...
    20 2B         1
    2B 20         1
    20 31         1"""

    _ITERATION2_VOCABULARY = """{
        ...
        "FF": 255,
        "E287": 256,
        "E28792": 257
    }"""

    _ITERATION1_DATA = IterationData(
        number=1,
        pair_frequencies=_ITERATION1_PAIR_FREQUENCIES,
        description=(
            "All pairs have the same frequency.\n"
            "For this example, we select two bytes of the arrow."
        ),
        selected_pair="E2 87",
        frequency=1,
        vocabulary=_ITERATION1_VOCABULARY,
        merge_rules="E2 87",
        merged_sequence=(
            "76 61 6C 20 66 20 3D 20 28 78 3A 20 49\n"
            "6E 74 29 20 E287 92 20 78 20 2B 20 31"
        ),
        merged_token="E287"
    )

    _ITERATION2_DATA = IterationData(
        number=2,
        pair_frequencies=_ITERATION2_PAIR_FREQUENCIES,
        description=(
            "All pairs still have the same frequency.\n"
            "This time, we select the remaining part of the arrow."
        ),
        selected_pair="E287 92",
        frequency=1,
        vocabulary=_ITERATION2_VOCABULARY,
        merge_rules="E2 87\nE287 92",
        merged_sequence=(
            "76 61 6C 20 66 20 3D 20 28 78 3A 20 49\n"
            "6E 74 29 20 E28792 20 78 20 2B 20 31"
        ),
        merged_token="E28792"
    )

    def construct(self):
        self.scene_initialisation()
        self.play_iteration0()
        self.play_iteration1()
        self.play_iteration2()
        self.play_runtime_tokenization()

    def scene_initialisation(self):
        grid = TokenizationScene.create_grid()
        self.add(grid)
        self.title = TokenizationScene.create_title("Byte-level BPE")
        self.add(self.title)

    def display_initial_pair_frequency_table(self, content: str):
        self.pair_frequency_table = (
            TokenizationScene.create_pair_frequency_table(content)
        )

        self.pair_frequency_table.next_to(
            self.byte_sequence,
            DOWN,
            buff=0.4,
            aligned_edge=LEFT
        )

        self.play_animation(
            FadeIn(self.pair_frequency_table),
            self._FADE_IN_DURATION
        )

        self.wait(2)

    def update_pair_frequency_table(self, content: str):
        new_pair_frequency_table = (
            TokenizationScene.create_pair_frequency_table(content)
        )

        new_pair_frequency_table.next_to(
            self.byte_sequence,
            DOWN,
            buff=0.4,
            aligned_edge=LEFT
        )

        self.play_animation(
            Transform(
                self.pair_frequency_table,
                new_pair_frequency_table
            ),
            duration=2.0
        )

        self.wait(2)

    def display_selected_pair(
            self,
            description: str,
            pair: str,
            frequency: int
    ):
        self.selected_pair = TokenizationScene.create_selected_pair(
            description,
            pair,
            frequency
        )

        self.selected_pair.next_to(
            self.pair_frequency_table,
            DOWN,
            buff=0.3,
            aligned_edge=LEFT
        )

        self.play_animation(
            FadeIn(self.selected_pair),
            self._FADE_IN_DURATION
        )

        self.wait(2)

    def play_iteration(self, iteration: Iteration):
        data = iteration.data

        self.change_title(f"Iteration {data.number}")

        iteration.prepare_strategy()

        iteration.pair_frequency_strategy(data.pair_frequencies)

        self.display_selected_pair(
            data.description,
            data.selected_pair,
            data.frequency
        )

        self.update_vocabulary(data.vocabulary)

        iteration.merge_rules_strategy(data.merge_rules)

        self.update_byte_sequence(
            data.merged_sequence,
            data.merged_token
        )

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

        self.subtitle = TokenizationScene.create_subtitle("UTF-8 Encoding")

        self.subtitle.next_to(
            self.input_sample,
            DOWN,
            buff=0.5,
            aligned_edge=LEFT
        )

        self.play_animation(
            FadeIn(self.subtitle),
            self._FADE_IN_DURATION
        )

        self.character_row, self.byte_row = self.play_utf8_row(
            "val f = ",
            self.subtitle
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



    def prepare_first_iteration(self):
        self.play(
            FadeOut(self.input_sample),
            FadeOut(self.subtitle),
            FadeOut(self.character_row),
            FadeOut(self.byte_row),
            FadeOut(self.second_character_row),
            FadeOut(self.second_byte_row),
            FadeOut(self.third_character_row),
            FadeOut(self.third_byte_row),
            FadeOut(self.fourth_character_row),
            FadeOut(self.fourth_byte_row),
            run_time=self._FADE_IN_DURATION
        )

        self.wait(2)

        self.byte_sequence = TokenizationScene.create_byte_sequence(
            "76 61 6C 20 66 20 3D 20 28 78 3A 20 49\n"
            "6E 74 29 20 E2 87 92 20 78 20 2B 20 31"
        )

        self.play_animation(
            FadeIn(self.byte_sequence),
            self._FADE_IN_DURATION
        )

        self.wait(2)

        self.play_animation(
            self.byte_sequence.animate
            .scale(0.7)
            .to_corner(UL, buff=0.4)
            .shift(DOWN * 0.6),
            duration=2.0
        )

        self.wait(1)

    def prepare_next_iteration(self):
        self.play_animation(
            FadeOut(self.selected_pair),
            duration=2.0
        )

    def display_initial_merge_rules(self, rules: str):
        self.merge_rules = TokenizationScene.create_merge_rules(
            rules
        )

        self.merge_rules.next_to(
            self.vocabulary,
            DOWN,
            buff=0.5,
            aligned_edge=LEFT
        )

        self.play_animation(
            FadeIn(self.merge_rules),
            self._FADE_IN_DURATION
        )

        self.wait(2)

    def update_merge_rules(self, rules: str):
        new_merge_rules = TokenizationScene.create_merge_rules(
            rules
        )

        new_merge_rules.next_to(
            self.vocabulary,
            DOWN,
            buff=0.5,
            aligned_edge=LEFT
        )

        self.play_animation(
            Transform(self.merge_rules, new_merge_rules),
            duration=2.0
        )

        self.wait(2)

    def update_vocabulary(self, vocabulary: str):
        new_vocabulary = TokenizationScene.create_vocabulary(
            vocabulary
        )

        new_vocabulary.move_to(
            self.vocabulary,
            aligned_edge=UL
        )

        self.play_animation(
            Transform(self.vocabulary, new_vocabulary),
            duration=2.0
        )

        self.wait(2)

    def update_byte_sequence(self, sequence: str, merged_token: str):
        new_byte_sequence = TokenizationScene.create_byte_sequence(
            sequence,
            t2c={merged_token: RED}
        )

        new_byte_sequence.scale(0.7)

        new_byte_sequence.move_to(
            self.byte_sequence,
            aligned_edge=UL
        )

        self.play_animation(
            Transform(self.byte_sequence, new_byte_sequence),
            duration=2.0
        )

        self.wait(2)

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

    def play_iteration1(self):
        iteration = Iteration(
            data=self._ITERATION1_DATA,
            prepare_strategy=self.prepare_first_iteration,
            pair_frequency_strategy=self.display_initial_pair_frequency_table,
            merge_rules_strategy=self.display_initial_merge_rules
        )

        self.play_iteration(iteration)


    def play_iteration2(self):
        iteration = Iteration(
            data=self._ITERATION2_DATA,
            prepare_strategy=self.prepare_next_iteration,
            pair_frequency_strategy=self.update_pair_frequency_table,
            merge_rules_strategy=self.update_merge_rules
        )

        self.play_iteration(iteration)

    def play_runtime_tokenization(self):
        self.change_title("Runtime Tokenization")

        self.play(
            FadeOut(self.byte_sequence),
            FadeOut(self.pair_frequency_table),
            FadeOut(self.selected_pair),
            run_time=self._FADE_IN_DURATION
        )

        self.wait(2)

        self.runtime_input_sample = TokenizationScene.create_code_sample(
            "val a = (y: Float) ⇒ y-1"
        )

        self.play_animation(
            FadeIn(self.runtime_input_sample),
            self._FADE_IN_DURATION
        )

        self.wait(2)

        self.runtime_subtitle = TokenizationScene.create_subtitle(
            "UTF-8 Encoding"
        )

        self.runtime_subtitle.next_to(
            self.runtime_input_sample,
            DOWN,
            buff=0.5,
            aligned_edge=LEFT
        )

        self.play_animation(
            FadeIn(self.runtime_subtitle),
            self._FADE_IN_DURATION
        )

        self.runtime_character_row, self.runtime_byte_row = self.play_utf8_row(
            "val a = ",
            self.runtime_subtitle
        )

        self.runtime_second_character_row, self.runtime_second_byte_row = self.play_utf8_row(
            "(y: Float) ",
            self.runtime_character_row
        )

        self.runtime_third_character_row, self.runtime_third_byte_row = self.play_utf8_row(
            "⇒",
            self.runtime_second_character_row.copy().shift(RIGHT * 0.7)
        )

        self.runtime_fourth_character_row, self.runtime_fourth_byte_row = self.play_utf8_row(
            " y-1",
            self.runtime_third_character_row.copy().align_to(
                self.runtime_second_character_row, LEFT
            )
        )

        self.play(
            FadeOut(self.runtime_input_sample),
            FadeOut(self.runtime_subtitle),
            FadeOut(self.runtime_character_row),
            FadeOut(self.runtime_byte_row),
            FadeOut(self.runtime_second_character_row),
            FadeOut(self.runtime_second_byte_row),
            FadeOut(self.runtime_third_character_row),
            FadeOut(self.runtime_third_byte_row),
            FadeOut(self.runtime_fourth_character_row),
            FadeOut(self.runtime_fourth_byte_row),
            run_time=self._FADE_IN_DURATION
        )

        self.wait(2)

        self.byte_sequence = TokenizationScene.create_byte_sequence(
            "76 61 6C 20 61 20 3D 20 28 79 3A 20 46\n"
            "6C 6F 61 74 29 20 E2 87 92 20 79 2D 31"
        )

        self.play_animation(
            FadeIn(self.byte_sequence),
            self._FADE_IN_DURATION
        )

        self.wait(2)

        self.runtime_merge_subtitle = TokenizationScene.create_subtitle(
            "Applying merge rule 1: E2 87"
        )

        self.runtime_merge_subtitle.next_to(
            self.byte_sequence,
            DOWN,
            buff=0.5,
            aligned_edge=LEFT
        )

        self.play_animation(
            FadeIn(self.runtime_merge_subtitle),
            self._FADE_IN_DURATION
        )

        self.wait(2)

        self.update_byte_sequence(
            "76 61 6C 20 61 20 3D 20 28 79 3A 20 46\n"
            "6C 6F 61 74 29 20 E287 92 20 79 2D 31",
            "E287"
        )

        new_merge_subtitle = TokenizationScene.create_subtitle(
            "Applying merge rule 2: E287 92"
        )

        new_merge_subtitle.next_to(
            self.byte_sequence,
            DOWN,
            buff=0.5,
            aligned_edge=LEFT
        )

        self.play_animation(
            Transform(self.runtime_merge_subtitle, new_merge_subtitle),
            duration=2.0
        )

        self.wait(2)

        self.update_byte_sequence(
            "76 61 6C 20 61 20 3D 20 28 79 3A 20 46\n"
            "6C 6F 61 74 29 20 E28792 20 79 2D 31",
            "E28792"
        )

        self.wait(2)

        self.play_animation(
            FadeOut(self.runtime_merge_subtitle),
            duration=2.0
        )

        self.token_ids = TokenizationScene.create_token_ids(
            "[118, 97, 108, 32, 97, 32, 61, 32,\n"
            " 40, 121, 58, 32, 70, 108, 111, 97, 116, 41,\n"
            " 32, 257, 32, 121, 45, 49]",
            t2c={"257": RED}
        )

        self.token_ids.next_to(
            self.byte_sequence,
            DOWN,
            buff=0.5,
            aligned_edge=LEFT
        )

        self.play_animation(
            FadeIn(self.token_ids),
            self._FADE_IN_DURATION
        )

        self.wait(3)

        self.change_title("Tokenization Complete")

        summary = Text(
            "26 UTF-8 bytes → 24 tokens\n"
            "E28792 → Token ID 257",
            font="Monospace",
            font_size=24,
            t2c={"E28792": RED, "257": RED}
        )

        summary.next_to(
            self.token_ids,
            DOWN,
            buff=0.6,
            aligned_edge=LEFT
        )

        self.play_animation(
            FadeIn(summary),
            self._FADE_IN_DURATION
        )

        self.wait(3)

        next_step = Text(
            "Next step: Token Embeddings",
            font_size=28,
            color=BLUE
        )

        next_step.to_edge(DOWN, buff=0.4)

        self.play_animation(
            FadeIn(next_step),
            self._FADE_IN_DURATION
        )

        self.wait(8)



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

    @staticmethod
    def create_byte_sequence(
            sequence: str,
            t2c: dict | None = None
    ) -> VGroup:
        header = Text(
            "Input byte sequence",
            font_size=24,
            color=BLUE
        )

        content = Text(
            sequence,
            font="Monospace",
            font_size=24,
            color=YELLOW,
            t2c=t2c
        )

        byte_sequence = VGroup(
            header,
            content
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)

        byte_sequence.to_corner(UL, buff=0.4)
        byte_sequence.shift(DOWN * 0.8)

        return byte_sequence

    @staticmethod
    def create_pair_frequency_table(content: str) -> VGroup:
        header = TokenizationScene.create_subtitle(
            "Byte Pair Frequencies"
        )

        table = Text(
            content,
            font="Monospace",
            font_size=16
        )

        table_group = VGroup(
            header,
            table
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)

        return table_group

    @staticmethod
    def create_selected_pair(description: str, pair: str, frequency: int) -> VGroup:
        explanation = Text(
            description,
            font_size=16,
            color=GRAY
        )

        selection = Text(
            f"Selected pair: {pair}\n"
            f"Frequency:     {frequency}",
            font="Monospace",
            font_size=20,
            color=GREEN
        )

        return VGroup(
            explanation,
            selection
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)

    @staticmethod
    def create_merge_rules(rules: str) -> VGroup:
        header = Text(
            "Merge Rules",
            font_size=24
        )

        content = Text(
            rules,
            font="Monospace",
            font_size=20,
            color=GREEN
        )

        return VGroup(
            header,
            content
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)

    @staticmethod
    def create_code_sample(code: str) -> Text:
        sample = Text(
            code,
            font="Monospace",
            font_size=24
        )

        sample.to_corner(UL, buff=0.4)
        sample.shift(DOWN * 0.8)

        return sample

    @staticmethod
    def create_token_ids(
            token_ids: str,
            t2c: dict | None = None
    ) -> VGroup:
        header = TokenizationScene.create_subtitle(
            "Token IDs"
        )

        content = Text(
            token_ids,
            font="Monospace",
            font_size=24,
            color=GREEN,
            t2c=t2c
        )

        return VGroup(
            header,
            content
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)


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
