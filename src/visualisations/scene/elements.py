from manim import *

from src.visualisations.scene.text import CharacterElements


class SceneElements:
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
    def create_character_row(text: str, expanded: bool = False) -> VGroup:
        characters = VGroup()

        for character in text:
            character_to_display = (
                CharacterElements.space_character(hidden=not expanded)
                if character == " "
                else CharacterElements.characters(character)
            )

            characters.add(character_to_display)

        characters.arrange(
            RIGHT,
            buff=0.35 if expanded else 0.02
        )

        return characters

    @staticmethod
    def create_subtitle(text: str) -> Text:
        return Text(
            text,
            font_size=24,
            color=BLUE
        )

