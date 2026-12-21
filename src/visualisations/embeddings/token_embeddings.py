from manim import *

from src.visualisations.scene.elements import SceneElements

class TokenEmbeddings(Scene):

    def construct(self):
        self.scene_initialisation()
        self.display_input()

        self.wait(1)
        self.display_token_ids()

        self.wait(1)
        self.display_embedding_matrix()

        self.display_input_embeddings()

        self.wait(3)

    def scene_initialisation(self):
        self.add(SceneElements.create_grid())
        self.add(SceneElements.create_title("Token Embeddings"))

    def display_input(self):
        self.input_code = Text(
            "basket.add(product);",
            font="Monospace",
            font_size=24
        )

        self.input_code.to_corner(UL, buff=0.4)
        self.input_code.shift(DOWN * 0.8)

        self.play(
            FadeIn(self.input_code, shift=RIGHT),
            run_time=1.5
        )

    def display_token_ids(self):
        subtitle = SceneElements.create_subtitle("Token IDs")
        subtitle.next_to(self.input_code, DOWN, aligned_edge=LEFT, buff=0.5)

        self.token_ids = VGroup(
            *[
                Text(str(token_id), font="Monospace", font_size=24, color=GREEN)
                for token_id in [142, 13, 78, 7, 256, 19]
            ]
        ).arrange(RIGHT, buff=0.3)

        self.token_ids.next_to(subtitle, DOWN, aligned_edge=LEFT, buff=0.25)

        self.play(FadeIn(subtitle))
        self.play(
            TransformFromCopy(self.input_code, self.token_ids),
            run_time=1.5
        )

    def display_embedding_matrix(self):
        subtitle = SceneElements.create_subtitle("Embedding Matrix")

        matrix_content = """\
            0    [ 0.12 -0.34  0.56  0.21 ]
            1    [-0.42  0.18  0.73 -0.11 ]
            ...
            7    [ 0.23  0.81 -0.15  0.32 ]
            ...
            13   [-0.17  0.45  0.62 -0.28 ]
            ...
            19   [ 0.34 -0.21  0.18  0.57 ]
            ...
            78   [ 0.91  0.32 -0.43  0.12 ]
            ...
            142  [ 0.72 -0.18  0.54  0.31 ]
            ...
            256  [-0.24  0.63  0.15  0.82 ]
            ..."""

        self.embedding_rows = VGroup(
            *[
                Text(line, font="Monospace", font_size=20)
                for line in matrix_content.splitlines()
            ]
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.1)

        matrix_group = VGroup(
            subtitle,
            self.embedding_rows
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)

        matrix_group.to_corner(UR, buff=0.4)
        matrix_group.shift(DOWN * 0.8)

        self.play(FadeIn(matrix_group), run_time=1.5)

    def display_input_embeddings(self):
        subtitle = SceneElements.create_subtitle("Input Embeddings")
        subtitle.next_to(
            self.token_ids, DOWN, aligned_edge=LEFT, buff=0.5
        )

        self.play(FadeIn(subtitle))

        row_indices = [11, 5, 9, 3, 13, 7]

        self.input_embeddings = VGroup()

        for token, row_index in zip(self.token_ids, row_indices):
            matrix_row = self.embedding_rows[row_index]

            token_highlight = SurroundingRectangle(
                token, color=YELLOW, buff=0.08
            )

            row_highlight = SurroundingRectangle(
                matrix_row, color=YELLOW, buff=0.08
            )

            self.play(Create(token_highlight), run_time=0.3)
            self.play(Create(row_highlight), run_time=0.3)

            vector_text = matrix_row.text.split("[", 1)[1]

            embedding = Text(
                "[" + vector_text,
                font="Monospace",
                font_size=20
            )

            anchor = (
                self.input_embeddings[-1]
                if len(self.input_embeddings) > 0
                else subtitle
            )

            embedding.next_to(
                anchor, DOWN, aligned_edge=LEFT, buff=0.15
            )

            self.play(
                TransformFromCopy(matrix_row, embedding),
                run_time=0.8
            )

            self.input_embeddings.add(embedding)

            self.play(
                FadeOut(token_highlight),
                FadeOut(row_highlight),
                run_time=0.3
            )