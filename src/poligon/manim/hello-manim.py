from manim import Scene, Text, Write, UP, BLUE

class HelloWorld(Scene):
    def construct(self):
        text = Text("Hello World!")

        self.play(Write(text))
        self.play(text.animate.shift(UP).set_color(BLUE))
        self.wait(2)