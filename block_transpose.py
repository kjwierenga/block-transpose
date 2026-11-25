from manim import *

N = 4        # matrix is N x N
B = 2        # block size
CELL = 0.9   # cell size

BLOCK_COLORS = {
    (0, 0): BLUE,
    (0, 1): GREEN,
    (1, 0): ORANGE,
    (1, 1): PURPLE,
}
LETTERS = {(0, 0): "A", (0, 1): "B", (1, 0): "C", (1, 1): "D"}


def with_T(letter, color, scale=0.9):
    """Letter with a small superscript T (no LaTeX needed)."""
    base = Text(letter, color=color, weight=BOLD).scale(scale)
    t = Text("T", color=color, weight=BOLD).scale(scale * 0.5)
    t.next_to(base, UR, buff=0.02).shift(DOWN * 0.12)
    return VGroup(base, t)


def brackets(width, height, color=WHITE):
    w, h, tick = width / 2, height / 2, 0.2
    left = VMobject(color=color).set_points_as_corners(
        [[-w + tick, h, 0], [-w, h, 0], [-w, -h, 0], [-w + tick, -h, 0]]
    )
    right = VMobject(color=color).set_points_as_corners(
        [[w - tick, h, 0], [w, h, 0], [w, -h, 0], [w - tick, -h, 0]]
    )
    return VGroup(left, right)


class BlockTranspose(Scene):
    def construct(self):
        # ---------------------------------------------------------- title
        title = Text("Blockwise transpose", weight=BOLD).scale(0.9).to_edge(UP)
        self.play(Write(title))
        self.wait(0.5)

        # ---------------------------------------------------------- matrix
        origin = LEFT * 3.2 + DOWN * 0.4

        def pos(i, j):
            return origin + RIGHT * (j - (N - 1) / 2) * CELL + DOWN * (i - (N - 1) / 2) * CELL

        entries = {}
        for i in range(N):
            for j in range(N):
                entries[i, j] = Text(str(i * N + j + 1)).scale(0.6).move_to(pos(i, j))

        rects = {}
        for I in range(N // B):
            for J in range(N // B):
                r = RoundedRectangle(
                    corner_radius=0.1,
                    width=B * CELL - 0.1,
                    height=B * CELL - 0.1,
                    color=BLOCK_COLORS[I, J],
                    fill_color=BLOCK_COLORS[I, J],
                    fill_opacity=0.2,
                    stroke_width=3,
                )
                r.move_to((pos(B * I, B * J) + pos(B * I + B - 1, B * J + B - 1)) / 2)
                rects[I, J] = r

        def block(I, J):
            return VGroup(
                rects[I, J],
                *[entries[B * I + a, B * J + b] for a in range(B) for b in range(B)],
            )

        blocks = {k: block(*k) for k in rects}
        brk = brackets(N * CELL + 0.3, N * CELL + 0.1).move_to(origin)

        self.play(Create(brk), *[FadeIn(entries[k]) for k in entries], run_time=1.5)
        self.play(*[FadeIn(r) for r in rects.values()])
        self.wait(0.5)

        # ---------------------------------------------------------- block form on the right
        form_center = RIGHT * 3.6 + UP * 1.4

        def block_matrix(cells, center):
            grid = VGroup(*[cells[k] for k in [(0, 0), (0, 1), (1, 0), (1, 1)]])
            for m, (dx, dy) in zip(grid, [(-1, 1), (1, 1), (-1, -1), (1, -1)]):
                m.move_to(center + RIGHT * dx * 0.55 + UP * dy * 0.45)
            return VGroup(brackets(2.4, 1.8).move_to(center), grid)

        letters_start = {
            k: Text(LETTERS[k], color=BLOCK_COLORS[k], weight=BOLD).scale(0.9)
            for k in rects
        }
        form = block_matrix(letters_start, form_center)
        form_label = Text("as 2×2 blocks", font_size=26).next_to(form, UP, buff=0.3)
        self.play(FadeIn(form), FadeIn(form_label))
        self.wait(1)

        # ---------------------------------------------------------- step 1: swap blocks
        step1 = Text("1. Transpose the block grid", font_size=30, color=YELLOW)
        step1.move_to(RIGHT * 3.6 + DOWN * 0.6)
        self.play(FadeIn(step1, shift=UP * 0.2))

        pB, pC = rects[0, 1].get_center(), rects[1, 0].get_center()
        letterB = letters_start[0, 1]
        letterC = letters_start[1, 0]
        lB, lC = letterB.get_center(), letterC.get_center()

        self.play(
            blocks[0, 1].animate(path_arc=-PI / 2).move_to(pC),
            blocks[1, 0].animate(path_arc=-PI / 2).move_to(pB),
            letterB.animate(path_arc=-PI / 2).move_to(lC),
            letterC.animate(path_arc=-PI / 2).move_to(lB),
            run_time=2.5,
        )
        self.wait(0.5)

        note1 = Text("Blocks move. Their contents don't.", font_size=24).next_to(step1, DOWN, buff=0.25)
        self.play(FadeIn(note1))
        self.wait(1.5)

        # ---------------------------------------------------------- step 2: transpose inside blocks
        step2 = Text("2. Transpose inside each block", font_size=30, color=YELLOW)
        step2.next_to(note1, DOWN, buff=0.5)
        self.play(FadeIn(step2, shift=UP * 0.2))

        swapped = {(0, 0): "A", (0, 1): "C", (1, 0): "B", (1, 1): "D"}
        color_at = {
            (0, 0): BLOCK_COLORS[0, 0],
            (0, 1): BLOCK_COLORS[1, 0],
            (1, 0): BLOCK_COLORS[0, 1],
            (1, 1): BLOCK_COLORS[1, 1],
        }

        # Build the swapped-letter targets explicitly
        slot = {
            (0, 0): form_center + LEFT * 0.55 + UP * 0.45,
            (0, 1): form_center + RIGHT * 0.55 + UP * 0.45,
            (1, 0): form_center + LEFT * 0.55 + DOWN * 0.45,
            (1, 1): form_center + RIGHT * 0.55 + DOWN * 0.45,
        }
        cur_letter = {
            (0, 0): letters_start[0, 0],
            (0, 1): letters_start[1, 0],  # C now in the top-right slot
            (1, 0): letters_start[0, 1],  # B now in the bottom-left slot
            (1, 1): letters_start[1, 1],
        }
        transforms = []
        for k in slot:
            target = with_T(swapped[k], color_at[k], scale=0.8).move_to(slot[k])
            transforms.append(ReplacementTransform(cur_letter[k], target))

        # Entries now sit in transposed-block positions. Collect them by current slot.
        def entries_in_slot(I, J):
            src = (J, I) if I != J else (I, J)  # block originally here
            return {
                (a, b): entries[B * src[0] + a, B * src[1] + b]
                for a in range(B)
                for b in range(B)
            }

        arcs = []
        for I in range(N // B):
            for J in range(N // B):
                e = entries_in_slot(I, J)
                p01, p10 = e[0, 1].get_center(), e[1, 0].get_center()
                arcs.append(e[0, 1].animate(path_arc=PI / 2).move_to(p10))
                arcs.append(e[1, 0].animate(path_arc=PI / 2).move_to(p01))

        self.play(*transforms, *arcs, run_time=2.5)
        self.wait(0.5)

        # ---------------------------------------------------------- reveal: it's the full transpose
        done = Text("= the ordinary transpose", font_size=30, color=GREEN)
        done.next_to(step2, DOWN, buff=0.5)
        self.play(FadeIn(done, shift=UP * 0.2))

        # Highlight the main-diagonal (fixed) entries to show it's M^T
        self.play(*[Indicate(entries[i, i], color=YELLOW, scale_factor=1.4) for i in range(N)])
        self.wait(2)

        self.play(*[FadeOut(m) for m in self.mobjects])
        self.wait(0.3)
