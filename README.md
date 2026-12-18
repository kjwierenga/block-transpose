# Block transpose

Two small [Manim](https://www.manim.community/) animations explaining how a blockwise matrix transpose works.

## Blockwise transpose
https://github.com/user-attachments/assets/ce8aacfc-24a7-4ba6-98ec-bebda07d2c9b

## On a CUDA device
https://github.com/user-attachments/assets/37464676-e62f-4ab0-b049-fd5020649674

| Scene | File | What it shows |
| --- | --- | --- |
| `BlockTranspose` | `block_transpose.py` | A 4×4 matrix split into 2×2 blocks: first transpose the block grid (B and C swap), then transpose inside each block. The result is the ordinary transpose. |
| `CudaBlockTranspose` | `cuda_block_transpose.py` | The same idea as a CUDA kernel: `blockIdx.x/y` pick the block, `threadIdx.x/y` pick the element, and a `__shared__` tile does the in-block transpose. One thread block is followed step by step (load, `__syncthreads()`, transposed store), then the other three run in parallel. |

The CUDA scene animates this kernel (2×2 thread blocks on a 4×4 matrix):

```cuda
__global__ void transpose(float *out, const float *in) {
  __shared__ float tile[2][2];
  int x = blockIdx.x*2 + threadIdx.x;
  int y = blockIdx.y*2 + threadIdx.y;
  tile[threadIdx.y][threadIdx.x] = in[y*4 + x];
  __syncthreads();
  x = blockIdx.y*2 + threadIdx.x;   // block indices swapped
  y = blockIdx.x*2 + threadIdx.y;
  out[y*4 + x] = tile[threadIdx.x][threadIdx.y];
}
// launch: transpose<<<dim3(2,2), dim3(2,2)>>>(out, in);
```

## Setup

Requires Python 3 and `ffmpeg`. LaTeX is **not** needed (all text uses Manim's `Text`). Manim's own system dependencies (cairo, pango) must be installed.

```sh
uv venv
uv pip install manim
```

## Render

```sh
# -ql = 480p15 (fast preview), -qh = 1080p60
.venv/bin/manim -qh block_transpose.py BlockTranspose
.venv/bin/manim -qh cuda_block_transpose.py CudaBlockTranspose
```

Output goes to `media/videos/<script>/<quality>/<Scene>.mp4` (git-ignored).

## Tweaking

Matrix size, block size and cell size are constants at the top of each script. The CUDA scene's kernel text and index arithmetic are hard-coded for a 4×4 matrix with 2×2 blocks, so changing `N`/`B` there also means updating the `CODE` listing and the walk-through step.
