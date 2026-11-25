from manim import *

N = 4         # matrix is N x N
B = 2         # thread-block size (blockDim = B x B)
CELL = 0.65   # matrix cell size
TCELL = 0.75  # cell size in the thread-block / shared-memory panels

BLOCK_COLORS = {(0, 0): BLUE, (0, 1): GREEN, (1, 0): ORANGE, (1, 1): PURPLE}

IN_C = LEFT * 4.5 + UP * 0.7
OUT_C = LEFT * 0.9 + UP * 0.7
PANEL_Y = -2.6
THREAD_C = LEFT * 4.5 + UP * PANEL_Y
TILE_C = LEFT * 0.9 + UP * PANEL_Y
CODE_C = RIGHT * 4.3
CAP_C = RIGHT * 4.3 + DOWN * 2.6

CODE = [
    (0, "__global__ void transpose("),
    (2, "float *out, const float *in) {"),
    (1, "__shared__ float tile[2][2];"),
    (1, "int x = blockIdx.x*2 + threadIdx.x;"),
    (1, "int y = blockIdx.y*2 + threadIdx.y;"),
    (1, "tile[threadIdx.y][threadIdx.x] = in[y*4 + x];"),
    (1, "__syncthreads();"),
    (1, "x = blockIdx.y*2 + threadIdx.x;"),
    (1, "y = blockIdx.x*2 + threadIdx.y;"),
    (1, "out[y*4 + x] = tile[threadIdx.x][threadIdx.y];"),
    (0, "}"),
]
T2C = {
    "blockIdx": YELLOW,
    "threadIdx": TEAL,
    "__shared__": RED_B,
    "__syncthreads": RED_B,
    "__global__": RED_B,
}


def grid_pos(center, i, j, cell):
    return center + RIGHT * (j - (B * 2 - 1) / 2) * cell + DOWN * (i - (B * 2 - 1) / 2) * cell


def brackets(width, height, color=WHITE):
    w, h, tick = width / 2, height / 2, 0.18
    left = VMobject(color=color).set_points_as_corners(
        [[-w + tick, h, 0], [-w, h, 0], [-w, -h, 0], [-w + tick, -h, 0]]
    )
    right = VMobject(color=color).set_points_as_corners(
        [[w - tick, h, 0], [w, h, 0], [w, -h, 0], [w - tick, -h, 0]]
    )
    return VGroup(left, right)


def val(n):
    return Text(str(n), font_size=26)


class CudaBlockTranspose(Scene):
    caption = None
    hl_rect = None

    # ---------------------------------------------------------- helpers
    def say(self, text, color=WHITE):
        new = Text(text, font_size=24, color=color)
        if new.width > 5.4:
            words = text.split(" ")
            best = min(range(1, len(words)), key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))))
            new = Text(" ".join(words[:best]) + "\n" + " ".join(words[best:]), font_size=24, color=color)
            if new.width > 5.4:
                new.scale_to_fit_width(5.4)
        new.move_to(CAP_C)
        if self.caption is None:
            self.play(FadeIn(new, shift=UP * 0.15), run_time=0.5)
        else:
            self.play(FadeOut(self.caption), FadeIn(new, shift=UP * 0.15), run_time=0.5)
        self.caption = new

    def highlight(self, *idx):
        top, bot = self.code_lines[idx[0] + 1], self.code_lines[idx[-1] + 1]  # +1: header spans 2 lines
        h = top.get_top()[1] - bot.get_bottom()[1] + 0.08
        r = Rectangle(width=self.code_w + 0.15, height=h, color=WHITE, stroke_width=2,
                      fill_color=WHITE, fill_opacity=0.12)
        r.move_to([self.code_left + (self.code_w + 0.15) / 2 - 0.07,
                   (top.get_top()[1] + bot.get_bottom()[1]) / 2, 0])
        if self.hl_rect is None:
            self.play(FadeIn(r), run_time=0.3)
        else:
            self.play(Transform(self.hl_rect, r), run_time=0.3)
            r = self.hl_rect
        self.hl_rect = r

    # ---------------------------------------------------------- scene
    def construct(self):
        title = Text("Blockwise transpose on a CUDA device", weight=BOLD).scale(0.7).to_edge(UP, buff=0.3)
        self.play(Write(title))

        # ---- matrices -------------------------------------------------------
        ent_in = {(i, j): val(i * N + j + 1).move_to(grid_pos(IN_C, i, j, CELL))
                  for i in range(N) for j in range(N)}

        def block_rect(center, I, J, color, opacity):
            r = RoundedRectangle(corner_radius=0.08, width=B * CELL - 0.08, height=B * CELL - 0.08,
                                 color=color, fill_color=color, fill_opacity=opacity, stroke_width=3)
            return r.move_to((grid_pos(center, B * I, B * J, CELL)
                              + grid_pos(center, B * I + 1, B * J + 1, CELL)) / 2)

        in_rects = {(I, J): block_rect(IN_C, I, J, BLOCK_COLORS[I, J], 0.2)
                    for I in range(2) for J in range(2)}
        # output block at (row r, col c) will hold input block (c, r)
        out_rects = {(I, J): block_rect(OUT_C, I, J, BLOCK_COLORS[J, I], 0.0)
                     for I in range(2) for J in range(2)}
        for r in out_rects.values():
            r.set_stroke(opacity=0.35)

        br_in = brackets(N * CELL + 0.3, N * CELL + 0.1).move_to(IN_C)
        br_out = brackets(N * CELL + 0.3, N * CELL + 0.1).move_to(OUT_C)
        in_lbl = Text("in", font_size=24, slant=ITALIC).move_to(IN_C + DOWN * 1.65)
        out_lbl = Text("out", font_size=24, slant=ITALIC).move_to(OUT_C + DOWN * 1.65)

        self.play(Create(br_in), Create(br_out),
                  *[FadeIn(e) for e in ent_in.values()], FadeIn(in_lbl), FadeIn(out_lbl))
        self.play(*[FadeIn(r) for r in in_rects.values()], *[FadeIn(r) for r in out_rects.values()])

        # ---- blockIdx labels ------------------------------------------------
        bx_hdr = Text("blockIdx.x", font_size=22, color=YELLOW).move_to(IN_C + UP * 2.05)
        by_hdr = Text("blockIdx.y", font_size=22, color=YELLOW).rotate(PI / 2).move_to(IN_C + LEFT * 1.95)
        bx_nums = [Text(str(k), font_size=22, color=YELLOW).move_to(
            [in_rects[0, k].get_center()[0], IN_C[1] + 1.65, 0]) for k in range(2)]
        by_nums = [Text(str(k), font_size=22, color=YELLOW).move_to(
            [IN_C[0] - 1.65, in_rects[k, 0].get_center()[1], 0]) for k in range(2)]
        self.play(FadeIn(bx_hdr), FadeIn(by_hdr), *[FadeIn(m) for m in bx_nums + by_nums])

        # ---- code -----------------------------------------------------------
        lines = VGroup()
        prev = None
        for indent, text in CODE:
            t = Text(text, font="Monospace", font_size=20, t2c=T2C)
            lines.add(t)
        lines.arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        # apply indentation after scaling so it is consistent
        lines.scale_to_fit_width(5.1) if lines.width > 5.1 else None
        char_w = lines[1].width / len(CODE[1][1])
        for (indent, _), t in zip(CODE, lines):
            t.shift(RIGHT * indent * 2 * char_w)
        lines.move_to(CODE_C + UP * 0.7)
        self.code_lines = lines
        self.code_left = lines.get_left()[0]
        self.code_w = lines.width
        self.play(FadeIn(lines))

        launch = Text("transpose<<<dim3(2,2), dim3(2,2)>>>(out, in);", font="Monospace", font_size=20)
        launch.scale_to_fit_width(lines.width * 0.95)
        launch.next_to(lines, DOWN, buff=0.35, aligned_edge=LEFT)
        self.play(FadeIn(launch))
        self.say("gridDim = (2,2): 4 thread blocks.  blockDim = (2,2): 4 threads each.")
        self.wait(1.5)

        # ================================================================
        # Walk through ONE thread block: blockIdx = (x=1, y=0)
        # ================================================================
        bx, by = 1, 0
        self.play(Indicate(in_rects[by, bx], color=WHITE, scale_factor=1.1),
                  in_rects[by, bx].animate.set_fill(opacity=0.45), run_time=1)
        self.say("Follow the thread block with blockIdx = (1, 0)", YELLOW)
        self.highlight(2, 3)

        # thread panel
        th_cells, th_tags = {}, VGroup()
        for ty in range(B):
            for tx in range(B):
                c = Square(TCELL, color=GREY_B, stroke_width=2)
                c.move_to(grid_pos(THREAD_C, 1 + ty, 1 + tx, TCELL) if False else
                          THREAD_C + RIGHT * (tx - 0.5) * TCELL + DOWN * (ty - 0.5) * TCELL)
                th_cells[ty, tx] = c
                tag = Text(f"({tx},{ty})", font_size=13, color=TEAL).move_to(c.get_corner(UL) + RIGHT * 0.2 + DOWN * 0.1)
                th_tags.add(tag)
        th_cells_g = VGroup(*th_cells.values())
        tx_hdr = Text("threadIdx.x", font_size=20, color=TEAL).next_to(th_cells_g, UP, buff=0.12)
        ty_hdr = Text("threadIdx.y", font_size=20, color=TEAL).rotate(PI / 2).next_to(th_cells_g, LEFT, buff=0.12)
        th_title = Text("thread block (1, 0)", font_size=20, color=GREEN).next_to(th_cells_g, DOWN, buff=0.15)

        def th_pos(ty, tx):
            return th_cells[ty, tx].get_center()

        self.play(FadeIn(th_cells_g), FadeIn(th_tags), FadeIn(tx_hdr), FadeIn(ty_hdr), FadeIn(th_title))
        self.say("Each thread gets a threadIdx = (x, y)", TEAL)
        self.wait(1)

        # shared-memory tile
        tile_cells = {}
        for r in range(B):
            for c in range(B):
                sq = Square(TCELL, color=RED_B, stroke_width=2)
                sq.move_to(TILE_C + RIGHT * (c - 0.5) * TCELL + DOWN * (r - 0.5) * TCELL)
                tile_cells[r, c] = sq
        tile_g = VGroup(*tile_cells.values())
        tile_title = Text("__shared__ tile[2][2]", font_size=20, color=RED_B).next_to(tile_g, DOWN, buff=0.15)
        self.play(FadeIn(tile_g), FadeIn(tile_title))

        # ---- 1) coalesced load: thread (tx,ty) -> in[by*2+ty][bx*2+tx] -> tile[ty][tx]
        self.highlight(4)
        self.say("Load: thread (tx,ty) reads one element of its block into tile[ty][tx]")
        loads = {}
        for ty in range(B):
            for tx in range(B):
                loads[ty, tx] = ent_in[B * by + ty, B * bx + tx].copy()
        self.add(*loads.values())
        self.play(*[loads[k].animate.move_to(th_pos(*k)) for k in loads], run_time=1.6)
        self.play(*[loads[(ty, tx)].animate.move_to(tile_cells[ty, tx].get_center())
                    for ty in range(B) for tx in range(B)], run_time=1.2)
        self.wait(0.5)

        # ---- 2) barrier
        self.highlight(5)
        self.say("__syncthreads(): wait until the whole tile is filled", RED_B)
        bar = DashedLine(TILE_C + LEFT * 1.3 + UP * 0.9, TILE_C + RIGHT * 1.3 + UP * 0.9, color=RED_B)
        self.play(Create(bar), Flash(bar.get_center(), color=RED_B, flash_radius=0.4), run_time=1)
        self.play(FadeOut(bar), run_time=0.3)

        # ---- 3) transposed store: thread (tx,ty) reads tile[tx][ty], writes out[bx*2+ty][by*2+tx]
        self.highlight(6, 7)
        self.say("Swap roles: output block index is (blockIdx.y, blockIdx.x)", YELLOW)
        self.play(Indicate(out_rects[bx, by], color=WHITE, scale_factor=1.1),
                  out_rects[bx, by].animate.set_fill(opacity=0.45).set_stroke(opacity=1), run_time=1.2)
        self.highlight(8)
        self.say("Store: thread (tx,ty) reads tile[tx][ty], writes out[ty][tx]")
        outs = {}
        stage = {}
        for ty in range(B):
            for tx in range(B):
                stage[ty, tx] = loads[tx, ty].copy()      # tile[tx][ty]
        self.add(*stage.values())
        self.play(*[stage[k].animate.move_to(th_pos(*k)) for k in stage], run_time=1.6)
        for ty in range(B):
            for tx in range(B):
                outs[B * bx + ty, B * by + tx] = stage[ty, tx]
        self.play(*[m.animate.move_to(grid_pos(OUT_C, i, j, CELL)) for (i, j), m in outs.items()],
                  run_time=1.4)
        self.wait(1)

        # clean up the per-block panels
        self.play(FadeOut(VGroup(th_cells_g, th_tags, tx_hdr, ty_hdr, th_title, tile_g, tile_title,
                                 *loads.values())), run_time=0.8)

        # ================================================================
        # Every other block does the same thing at the same time
        # ================================================================
        self.say("The other 3 blocks run the same code in parallel", YELLOW)
        self.wait(0.5)
        others = []
        for i in range(N):
            for j in range(N):
                if (i, j) in outs:
                    continue
                c = ent_in[j, i].copy()   # out[i][j] = in[j][i]
                outs[i, j] = c
                others.append(c)
        self.add(*others)
        self.play(
            *[out_rects[I, J].animate.set_fill(opacity=0.2).set_stroke(opacity=1)
              for I in range(2) for J in range(2) if (I, J) != (bx, by)],
            *[in_rects[I, J].animate.set_fill(opacity=0.45) for I in range(2) for J in range(2)
              if (I, J) != (by, bx)],
            run_time=0.8)
        moves = []
        for (i, j), m in outs.items():
            if m in others:
                moves.append(m.animate(path_arc=PI / 3).move_to(grid_pos(OUT_C, i, j, CELL)))
        self.play(*moves, run_time=2.5)
        self.play(FadeOut(self.hl_rect))
        self.say("out[i][j] = in[j][i]  ✓  the full transpose", GREEN)
        self.play(*[Indicate(outs[i, i], color=YELLOW, scale_factor=1.4) for i in range(N)])
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])
