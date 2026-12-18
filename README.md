# computational-science

Cross-platform Python lab for physics and computational science simulations, plotting, video/image processing, and 2D/3D animation.

## Prerequisites

Install [`uv`](https://docs.astral.sh/uv/) on Linux, macOS, or Windows (`x86_64` or `arm64`). `uv` installs the standalone Python runtime pinned in `.python-version` (`3.14`) and resolves exact package versions from the universal lockfile `uv.lock`.

## Project Layout

| Path | Role |
| --- | --- |
| `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` | Protected entry instructions synced 1:1 across repositories (read-only for agents) |
| `docs/agent-rules.md` | Protected shared agent rules synced 1:1 across repositories (read-only for agents) |
| `docs/agent-guide.md` | Project-specific agent guide for `computational-science` |
| `README.md` | Project-specific overview, setup, layout, and coding style |
| `pyproject.toml` | Python version range, core/optional/dev dependencies, `uv` and `ruff` settings |
| `.python-version` | Pinned Python minor version (`3.14`) |
| `uv.lock` | Cross-platform universal lockfile (Linux, macOS, Windows; `x86_64`, `arm64`) |
| `lab.py` | Zero-dependency Python CLI helper for sync, extras, local PyTorch, and formatting |
| `src/<domain>/<subfield>/` | Simulations organized by standard English physics terminology (e.g., `src/mechanics/dynamics/double_pendulum.py`) |
| `requirements.local.example.txt` | Template for machine-specific untracked packages (e.g., PyTorch) |
| `.editorconfig` / `.gitattributes` / `.gitignore` | Cross-OS formatting, LF line endings, and Git ignore rules |

## Package Stack

- **Core (default plain Python, desktop GUI enabled)**:
  - Numerical & physics: `numpy`, `scipy`, `sympy`, `numba`, `pint`
  - Plotting & 2D/3D animation: `matplotlib`, `pillow`, `imageio`, `imageio-ffmpeg`
  - Desktop GUI & OpenCV (`gui` default group): `opencv-python` (`cv2.imshow()`) and `pyqt6` (interactive Qt6 `matplotlib` windows)
- **Dev (`dev` default group)**: `ruff`, `pytest`
- **Optional `--headless` (`headless` group, mutually exclusive with `gui`)**: `opencv-python-headless` for headless Linux servers, WSL, or containers without display servers
- **Optional `--extra notebook`**: `jupyterlab`, `ipykernel`, `ipympl`
- **Optional `--extra viz3d`**: `plotly` (portable WebGL 3D HTML animations), `pyvista` / `vtk` (3D mesh and volume rendering)
- **Local only (untracked `requirements.local.txt`)**: hardware-specific packages such as PyTorch (`mps`, `cuda`, `xpu`, `cpu`)

## Quick Start

Use `lab.py` (works with system `python3` before `.venv` exists) or run `uv` directly:

```bash
python3 lab.py sync          # default plain Python environment (uv sync --locked)
python3 lab.py status        # check uv, .venv, and installed modules
```

### Run the Reference Simulation

```bash
uv run python src/mechanics/dynamics/double_pendulum.py
```

The script integrates a chaotic double pendulum with `scipy.integrate.solve_ivp` (`DOP853`), saves two files under `output/mechanics/dynamics/` (mirroring `src/` 1:1), and opens interactive desktop windows:

- `output/mechanics/dynamics/double_pendulum_analysis.png` — trajectory and mechanical energy drift plot
- `output/mechanics/dynamics/double_pendulum.gif` — animation rendered with `matplotlib` and `pillow`

To save outputs without opening windows (headless servers or batch runs):

```bash
uv run python src/mechanics/dynamics/double_pendulum.py --headless
```

### Directory Naming Convention (`src/`)

Use lowercase `snake_case` names based on standard English physics society terminology (APS / IOP):

- `mechanics/dynamics`, `mechanics/statics`, `mechanics/analytical`, `mechanics/celestial`
- `fluid_dynamics`, `continuum_mechanics`, `acoustics`
- `electromagnetism`, `optics`, `plasma_physics`
- `thermodynamics`, `statistical_mechanics`
- `quantum_mechanics`, `condensed_matter`, `nuclear_physics`, `particle_physics`
- `astrophysics`, `relativity`, `computational_methods`

Simulation artifacts under `output/` mirror the `src/` directory tree 1:1 (for example, `src/mechanics/dynamics/double_pendulum.py` writes to `output/mechanics/dynamics/`).

## Optional Modes

### Headless Mode (Servers / CI / Containers)

Default setup installs `opencv-python` and `pyqt6` so desktop windows (`cv2.imshow()`, `plt.show()`) work out of the box. To switch to `opencv-python-headless` without GUI libraries:

```bash
python3 lab.py sync --headless
```

Or manually:

```bash
uv sync --locked --no-group gui --group headless
```

Return to the default GUI environment at any time:

```bash
python3 lab.py sync
```

### Jupyter Mode

```bash
python3 lab.py jupyter       # syncs --extra notebook and launches JupyterLab
```

Or manually:

```bash
uv sync --locked --extra notebook
uv run jupyter lab
```

Return to the default plain Python environment at any time:

```bash
python3 lab.py sync
```

### Advanced 3D Visualization and Animation

Basic 3D animations (`mpl_toolkits.mplot3d` + `FuncAnimation` to GIF/MP4) work in the default environment. For interactive WebGL 3D (`plotly`) or high-resolution mesh and volume rendering (`pyvista` / `vtk`):

```bash
python3 lab.py sync --viz3d
```

Combine optional extras when needed:

```bash
python3 lab.py sync --notebook --viz3d
```

### Hardware-Specific Packages (PyTorch)

PyTorch binaries depend on each machine's accelerator (Apple Silicon MPS, NVIDIA CUDA, Intel Lunar Lake XPU, or CPU-only), so they stay outside `pyproject.toml` and `uv.lock`.

Install locally into `.venv` without modifying Git-tracked files:

```bash
python3 lab.py local-torch mps     # Apple Silicon (macOS arm64)
python3 lab.py local-torch cuda    # NVIDIA GPU (default --cuda-index cu128)
python3 lab.py local-torch xpu     # Intel Arc / Lunar Lake GPU
python3 lab.py local-torch cpu     # CPU-only
python3 lab.py local-torch none    # remove local config and restore exact lockfile
```

`lab.py local-torch` writes the gitignored `requirements.local.txt` (matching `requirements.local.example.txt`) and runs `uv pip install -r requirements.local.txt`. Subsequent `python3 lab.py sync` calls automatically pass `--inexact` while `requirements.local.txt` exists; pass `--exact` to remove local packages.

## Coding Style and Formatting

Formatting and linting follow PEP 8 via `.editorconfig` (UTF-8, LF line endings, 4-space Python with 100-character limit, 2-space shell/TOML/YAML/JSON/Markdown) and `[tool.ruff]` in `pyproject.toml` (`E`, `W`, `F`, `I`, `N`, `UP`, `B`, `NPY`, `PERF`; `N803`/`N806` allowed for uppercase physics and math symbols).

Code style guidelines for this repository:

- Follow standard PEP 8 layout, naming, and type annotations.
- Prefer explicit, procedural C-style control flow and flat functions over clever or implicit Pythonic idioms (avoid unnecessary comprehensions, nested lambdas, metaprogramming, or dense one-liners).
- Use a Pythonic construct only when it directly clarifies the underlying mathematics/logic or is measurably faster (for example, NumPy vectorization, Numba `@njit` loops, or faster built-ins).
- Prioritize numerical performance in simulation hot paths.
- Keep simulation scripts self-contained; minimize helper scripts and shared common code unless duplication clearly harms maintainability.

```bash
python3 lab.py format        # ruff format . && ruff check --fix .
python3 lab.py check         # ruff check . && ruff format --check .
```

## License

[BSD Zero Clause License (0BSD)](LICENSE).
