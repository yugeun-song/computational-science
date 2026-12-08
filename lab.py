import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOCAL_REQS = ROOT / "requirements.local.txt"


def require_uv() -> str:
    uv_bin = shutil.which("uv")
    if uv_bin is None:
        raise SystemExit("uv is not installed or not in PATH: https://docs.astral.sh/uv/")
    return uv_bin


def run_cmd(cmd: list[str], *, dry_run: bool = False) -> int:
    print("+", " ".join(cmd))
    if dry_run:
        return 0
    return subprocess.run(cmd, cwd=ROOT, check=False).returncode


def build_sync_cmd(
    uv_bin: str,
    *,
    notebook: bool = False,
    viz3d: bool = False,
    all_extras: bool = False,
    headless: bool = False,
    exact: bool = False,
    dry_run: bool = False,
) -> list[str]:
    cmd = [uv_bin, "sync", "--locked"]
    if headless:
        cmd.extend(["--no-group", "gui", "--group", "headless"])
    if all_extras:
        cmd.append("--all-extras")
    else:
        if notebook:
            cmd.extend(["--extra", "notebook"])
        if viz3d:
            cmd.extend(["--extra", "viz3d"])
    if not exact and LOCAL_REQS.exists():
        cmd.append("--inexact")
    if dry_run:
        cmd.append("--dry-run")
    return cmd


def cmd_sync(args: argparse.Namespace) -> int:
    uv_bin = require_uv()
    cmd = build_sync_cmd(
        uv_bin,
        notebook=args.notebook,
        viz3d=args.viz3d,
        all_extras=args.all_extras,
        headless=args.headless,
        exact=args.exact,
        dry_run=args.dry_run,
    )
    return run_cmd(cmd)


def torch_lines(backend: str, cuda_index: str) -> list[str]:
    if backend == "mps":
        return ["torch"]
    if backend == "cuda":
        return [f"--extra-index-url https://download.pytorch.org/whl/{cuda_index}", "torch"]
    if backend == "xpu":
        return ["--extra-index-url https://download.pytorch.org/whl/xpu", "torch"]
    if backend == "cpu":
        return ["--extra-index-url https://download.pytorch.org/whl/cpu", "torch"]
    raise ValueError(f"Unsupported backend: {backend}")


def cmd_local_torch(args: argparse.Namespace) -> int:
    uv_bin = require_uv()
    if args.backend == "none":
        if args.dry_run:
            print(f"[dry-run] Would remove {LOCAL_REQS.name} if present")
            return run_cmd([uv_bin, "sync", "--locked", "--dry-run"])
        if LOCAL_REQS.exists():
            LOCAL_REQS.unlink()
            print(f"Removed {LOCAL_REQS.name}")
        return run_cmd([uv_bin, "sync", "--locked"])

    content = "\n".join(torch_lines(args.backend, args.cuda_index)) + "\n"
    if args.dry_run:
        print(f"[dry-run] Would write {LOCAL_REQS.name}:\n{content}", end="")
        return run_cmd([uv_bin, "pip", "install", "-r", str(LOCAL_REQS)], dry_run=True)

    LOCAL_REQS.write_text(content, encoding="utf-8", newline="\n")
    print(f"Wrote {LOCAL_REQS.name} ({args.backend})")
    return run_cmd([uv_bin, "pip", "install", "-r", str(LOCAL_REQS)])


def cmd_jupyter(args: argparse.Namespace) -> int:
    uv_bin = require_uv()
    rc = run_cmd(
        build_sync_cmd(uv_bin, notebook=True, dry_run=args.dry_run),
    )
    if rc != 0:
        return rc
    return run_cmd([uv_bin, "run", "jupyter", "lab"], dry_run=args.dry_run)


def cmd_format(_args: argparse.Namespace) -> int:
    uv_bin = require_uv()
    rc = run_cmd([uv_bin, "run", "ruff", "format", "."])
    if rc != 0:
        return rc
    return run_cmd([uv_bin, "run", "ruff", "check", "--fix", "."])


def cmd_check(_args: argparse.Namespace) -> int:
    uv_bin = require_uv()
    rc = run_cmd([uv_bin, "run", "ruff", "check", "."])
    if rc != 0:
        return rc
    return run_cmd([uv_bin, "run", "ruff", "format", "--check", "."])


def cmd_status(_args: argparse.Namespace) -> int:
    uv_bin = require_uv()
    uv_ver = subprocess.run(
        [uv_bin, "--version"], cwd=ROOT, capture_output=True, text=True, check=False
    ).stdout.strip()
    venv_exists = (ROOT / ".venv").exists()
    print(f"Project: {ROOT.name}")
    print(f"uv: {uv_ver}")
    print(f".venv: {'present' if venv_exists else 'missing'}")
    print(f"{LOCAL_REQS.name}: {'present' if LOCAL_REQS.exists() else 'absent'}")

    if not venv_exists:
        return 0

    probe = (
        "import importlib.util as u; "
        "mods = ['numpy', 'scipy', 'matplotlib', 'cv2', 'PyQt6', "
        "'jupyterlab', 'plotly', 'pyvista', 'torch']; "
        "print(' '.join(f'{m}:{\"yes\" if u.find_spec(m) else \"no\"}' for m in mods))"
    )
    res = subprocess.run(
        [uv_bin, "run", "--no-sync", "python", "-c", probe],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode == 0:
        print("Modules:", res.stdout.strip())
    return res.returncode


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lab.py",
        description="Cross-platform environment helper for computational-science.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_sync = sub.add_parser("sync", help="Sync uv environment from uv.lock")
    p_sync.add_argument("--notebook", action="store_true", help="Include JupyterLab extra")
    p_sync.add_argument("--viz3d", action="store_true", help="Include Plotly and PyVista extra")
    p_sync.add_argument("--all-extras", action="store_true", help="Include all optional extras")
    p_sync.add_argument(
        "--headless",
        action="store_true",
        help="Switch from default GUI (OpenCV + PyQt6) to headless OpenCV for servers/CI",
    )
    p_sync.add_argument(
        "--exact",
        action="store_true",
        help="Remove extraneous local packages even if requirements.local.txt exists",
    )
    p_sync.add_argument(
        "--dry-run", action="store_true", help="Preview sync without changing .venv"
    )
    p_sync.set_defaults(func=cmd_sync)

    p_torch = sub.add_parser(
        "local-torch",
        help="Configure and install local (gitignored) PyTorch for this machine's hardware",
    )
    p_torch.add_argument("backend", choices=["mps", "cuda", "xpu", "cpu", "none"])
    p_torch.add_argument(
        "--cuda-index", default="cu128", help="PyTorch CUDA wheel tag (default: cu128)"
    )
    p_torch.add_argument(
        "--dry-run", action="store_true", help="Preview without modifying files or .venv"
    )
    p_torch.set_defaults(func=cmd_local_torch)

    p_jup = sub.add_parser("jupyter", help="Enable notebook extra and start JupyterLab")
    p_jup.add_argument("--dry-run", action="store_true", help="Preview commands without running")
    p_jup.set_defaults(func=cmd_jupyter)

    p_fmt = sub.add_parser("format", help="Auto-fix lint issues and format Python files with ruff")
    p_fmt.set_defaults(func=cmd_format)

    p_chk = sub.add_parser("check", help="Run ruff lint and format checks")
    p_chk.set_defaults(func=cmd_check)

    p_st = sub.add_parser("status", help="Show environment and installed optional modules")
    p_st.set_defaults(func=cmd_status)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
