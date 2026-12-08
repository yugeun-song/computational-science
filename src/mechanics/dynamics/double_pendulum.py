import argparse
from pathlib import Path

import matplotlib
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter
from scipy.integrate import solve_ivp

G = 9.81
L1 = 1.0
L2 = 1.0
M1 = 1.0
M2 = 1.0


def derivatives(_t: float, state: np.ndarray) -> np.ndarray:
    theta1, omega1, theta2, omega2 = state
    delta = theta2 - theta1
    sin_d = np.sin(delta)
    cos_d = np.cos(delta)

    denom1 = (M1 + M2) * L1 - M2 * L1 * cos_d * cos_d
    denom2 = (L2 / L1) * denom1

    alpha1 = (
        M2 * L1 * omega1 * omega1 * sin_d * cos_d
        + M2 * G * np.sin(theta2) * cos_d
        + M2 * L2 * omega2 * omega2 * sin_d
        - (M1 + M2) * G * np.sin(theta1)
    ) / denom1

    alpha2 = (
        -M2 * L2 * omega2 * omega2 * sin_d * cos_d
        + (M1 + M2) * G * np.sin(theta1) * cos_d
        - (M1 + M2) * L1 * omega1 * omega1 * sin_d
        - (M1 + M2) * G * np.sin(theta2)
    ) / denom2

    return np.array([omega1, alpha1, omega2, alpha2])


def cartesian_positions(
    theta1: np.ndarray, theta2: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    x1 = L1 * np.sin(theta1)
    y1 = -L1 * np.cos(theta1)
    x2 = x1 + L2 * np.sin(theta2)
    y2 = y1 - L2 * np.cos(theta2)
    return x1, y1, x2, y2


def mechanical_energy(states: np.ndarray) -> np.ndarray:
    theta1, omega1, theta2, omega2 = states
    v1_sq = (L1 * omega1) ** 2
    v2_sq = v1_sq + (L2 * omega2) ** 2 + 2.0 * L1 * L2 * omega1 * omega2 * np.cos(theta1 - theta2)
    kinetic = 0.5 * M1 * v1_sq + 0.5 * M2 * v2_sq
    y1 = -L1 * np.cos(theta1)
    y2 = y1 - L2 * np.cos(theta2)
    potential = M1 * G * y1 + M2 * G * y2
    return kinetic + potential


def build_analysis_plot(
    t: np.ndarray,
    x2: np.ndarray,
    y2: np.ndarray,
    energy: np.ndarray,
    output_path: Path,
    *,
    show: bool,
) -> None:
    import matplotlib.pyplot as plt

    fig, (ax_traj, ax_energy) = plt.subplots(1, 2, figsize=(11, 4.5), constrained_layout=True)

    ax_traj.plot(x2, y2, linewidth=0.9, color="#1f77b4")
    ax_traj.set_title("Second Bob Trajectory")
    ax_traj.set_xlabel("x (m)")
    ax_traj.set_ylabel("y (m)")
    ax_traj.set_aspect("equal", adjustable="box")
    ax_traj.grid(True, alpha=0.3)

    energy_drift = energy - energy[0]
    ax_energy.plot(t, energy_drift, linewidth=1.2, color="#d62728")
    ax_energy.set_title("Mechanical Energy Drift")
    ax_energy.set_xlabel("t (s)")
    ax_energy.set_ylabel("E(t) - E(0) (J)")
    ax_energy.grid(True, alpha=0.3)

    fig.savefig(output_path, dpi=150)
    if not show:
        plt.close(fig)


def build_animation(
    t: np.ndarray,
    x1: np.ndarray,
    y1: np.ndarray,
    x2: np.ndarray,
    y2: np.ndarray,
    output_path: Path,
    *,
    fps: int = 30,
    show: bool,
) -> FuncAnimation | None:
    import matplotlib.pyplot as plt

    limit = L1 + L2 + 0.25
    trail_length = 45

    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    ax.set_xlim(-limit, limit)
    ax.set_ylim(-limit, limit)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_title("Double Pendulum Simulation")
    ax.grid(True, alpha=0.3)

    (rod_line,) = ax.plot([], [], "o-", lw=2.2, color="#1f77b4", markersize=7)
    (trail_line,) = ax.plot([], [], "-", lw=1.2, color="#ff7f0e", alpha=0.75)
    time_text = ax.text(0.03, 0.94, "", transform=ax.transAxes)

    def update(frame: int) -> tuple[object, ...]:
        rod_line.set_data([0.0, x1[frame], x2[frame]], [0.0, y1[frame], y2[frame]])
        start = max(0, frame - trail_length)
        trail_line.set_data(x2[start : frame + 1], y2[start : frame + 1])
        time_text.set_text(f"t = {t[frame]:.2f} s")
        return rod_line, trail_line, time_text

    anim = FuncAnimation(fig, update, frames=len(t), interval=1000 / fps, blit=True)
    anim.save(output_path, writer=PillowWriter(fps=fps))
    if show:
        return anim
    plt.close(fig)
    return None


def output_directory() -> Path:
    script_path = Path(__file__).resolve()
    for parent in script_path.parents:
        if (parent / "pyproject.toml").exists():
            rel_dir = script_path.parent.relative_to(parent / "src")
            return parent / "output" / rel_dir
    return Path.cwd() / "output"


def main() -> None:
    parser = argparse.ArgumentParser(description="Double pendulum ODE simulation and animation.")
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Save plots and animation without opening desktop GUI windows",
    )
    args = parser.parse_args()
    show = not args.headless

    if args.headless:
        matplotlib.use("Agg")

    fps = 30
    duration = 6.0
    t_eval = np.linspace(0.0, duration, int(duration * fps) + 1)
    initial_state = np.array([np.deg2rad(120.0), 0.0, np.deg2rad(-10.0), 0.0])

    sol = solve_ivp(
        derivatives,
        (0.0, duration),
        initial_state,
        method="DOP853",
        t_eval=t_eval,
        rtol=1e-10,
        atol=1e-12,
    )
    if not sol.success:
        raise RuntimeError(f"ODE solver failed: {sol.message}")

    x1, y1, x2, y2 = cartesian_positions(sol.y[0], sol.y[2])
    energy = mechanical_energy(sol.y)

    output_dir = output_directory()
    output_dir.mkdir(parents=True, exist_ok=True)

    plot_path = output_dir / "double_pendulum_analysis.png"
    gif_path = output_dir / "double_pendulum.gif"

    build_analysis_plot(sol.t, x2, y2, energy, plot_path, show=show)
    _anim = build_animation(sol.t, x1, y1, x2, y2, gif_path, fps=fps, show=show)

    max_drift = float(np.max(np.abs(energy - energy[0])))
    print(f"Max energy drift: {max_drift:.3e} J")
    print(f"Saved plot: {plot_path}")
    print(f"Saved animation: {gif_path}")

    if show:
        import matplotlib.pyplot as plt

        plt.show()


if __name__ == "__main__":
    main()
