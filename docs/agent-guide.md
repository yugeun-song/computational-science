# computational-science

Cross-platform Python lab for physics and computational science simulations,
plotting, image/video processing, and 2D/3D animation, managed with `uv`.

- `README.md` covers the directory layout, `uv` setup, optional modes
  (`--headless`, `--extra notebook`, `--extra viz3d`), local untracked
  hardware-specific packages (`requirements.local.txt`), and `lab.py` commands.
- Place simulation scripts under `src/<domain>/<subfield>/` using lowercase
  `snake_case` names from standard English physics society terminology
  (APS / IOP), such as `src/mechanics/dynamics/double_pendulum.py`.
- Mirror `src/` 1:1 under `output/` for generated plots, animations, and data
  (for example, `src/mechanics/dynamics/double_pendulum.py` writes to
  `output/mechanics/dynamics/`). `output/` is gitignored.
- Follow the coding style and formatting rules in `README.md` ("Coding Style
  and Formatting"). Run `python3 lab.py format` and `python3 lab.py check`
  before finishing Python edits.
- Keep `pyproject.toml` and `uv.lock` portable across Linux, macOS, and Windows
  (`x86_64` and `arm64`). Never add hardware-specific packages such as PyTorch
  (MPS, CUDA, XPU) to tracked dependency files; manage them locally via
  `requirements.local.txt` (`python3 lab.py local-torch <backend>`).
