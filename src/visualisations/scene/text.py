from manim import Text, YELLOW


class CharacterElements:

    @staticmethod
    def space_character(hidden: bool) -> Text:
        return CharacterElements.hidden_space() if hidden else CharacterElements.characters("[ ]")

    @staticmethod
    def characters(character: str) -> Text:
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
