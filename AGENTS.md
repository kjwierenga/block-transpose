# Agent instructions

## Project

Manim animations explaining blockwise matrix transpose (`block_transpose.py`, `cuda_block_transpose.py`). See `README.md` for setup and render commands.

- Use the local `.venv` (`.venv/bin/manim ...`). Preview with `-ql`, final renders with `-qh`.
- LaTeX is not installed. Use `Text`, not `Tex`/`MathTex`.
- `media/` and `.venv/` are git-ignored. Never commit rendered output.
- The CUDA scene's kernel listing is hard-coded for a 4×4 matrix with 2×2 blocks. If the index arithmetic changes, update the `CODE` listing, the walk-through steps and the README together.

## Git

- Commit only when asked.
