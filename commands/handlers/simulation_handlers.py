import time
import matplotlib.pyplot as plt
import numpy as np
from po_solver.POSolver import Polarization, POSolver
import os
from PySide6.QtWidgets import QApplication

from commands.handlers.base_handler import CommandHandler
from model.project import get_project


class StartSimulationHandler(CommandHandler):
    def parse_sweep(self, sweep_str: str) -> np.ndarray:
        try:
            # Format: start:stop,step_size
            parts = sweep_str.replace(":", ",").split(",")
            if len(parts) != 3:
                raise ValueError("Sweep must be in format start:stop,step_size")
            start = float(parts[0])
            stop = float(parts[1])
            step = float(parts[2])
            if step <= 0:
                raise ValueError("Step size must be positive")
            # Use arange with a small epsilon to include stop value if it is a multiple of step
            return np.arange(start, stop + step * 0.1, step)
        except Exception as e:
            raise ValueError(f"Invalid sweep format '{sweep_str}': {e}")

    def do(self) -> tuple[bool, str]:
        print("Starting simulation...")
        try:
            az_sweep = self.parse_sweep(self.args.azimuth)
        except ValueError as e:
            return False, str(e)

        if len(az_sweep) == 0:
            return False, "Azimuth sweep is empty."

        self.elevation = self.args.elevation
        self.frequency = self.args.frequency * 1e9  # Convert GHz to Hz
        self.rays_per_wavelength = self.args.rays_per_wavelength
        self.max_bounces = self.args.max_bounces

        filename = (
            get_project().scene.models[0].asset.file_path
        )  # TODO: Support multiple models
        project_dir = get_project().project_dir
        filename = os.path.join(project_dir, filename)

        solver = POSolver()
        try:
            solver.load_mesh(filename)
        except Exception as e:
            return False, f"Failed to load mesh: {e}"

        def RCS(E_theta, E_phi, r0):
            return 10 * np.log10(
                4 * np.pi * r0**2 * (abs(E_theta) ** 2 + abs(E_phi) ** 2)
            )

        plt.ion()
        fig, ax = plt.subplots(subplot_kw={"projection": "polar"}, figsize=(8, 8))
        ax.set_theta_zero_location("N")
        ax.set_theta_direction(-1)
        ax.set_title(
            f"RCS Polar Plot (Azimuth Sweep at EL={self.elevation}°)",
            va="bottom",
        )
        ax.set_rlabel_position(45)

        az_rad = []
        rcs_vals = []
        (line,) = ax.plot([], [], color="blue", linewidth=2)

        # Force an initial draw to show the window
        plt.show(block=False)
        plt.pause(0.1)

        tic = time.time()

        # Determine update frequency to keep UI responsive
        update_freq = max(1, len(az_sweep) // 100)

        try:
            for i, a in enumerate(az_sweep):
                E1, r0 = solver.simulate(
                    Polarization.HH,
                    a,
                    self.elevation,
                    self.frequency,
                    self.rays_per_wavelength,
                    self.max_bounces,
                )

                rcs_val = RCS(E1, 0, r0)

                az_rad.append(np.deg2rad(a))
                rcs_vals.append(rcs_val)

                # Update plot periodically or on last point
                if i % update_freq == 0 or i == len(az_sweep) - 1:
                    line.set_data(az_rad, rcs_vals)
                    ax.relim()
                    ax.autoscale_view()

                    # Force Matplotlib to draw
                    fig.canvas.draw_idle()
                    fig.canvas.flush_events()

                    # Keep the main PySide6 app responsive
                    app = QApplication.instance()
                    if app:
                        app.processEvents()

                    plt.pause(0.001)
        except Exception as e:
            plt.ioff()
            return False, f"Simulation error: {e}"

        toc = time.time()
        plt.ioff()
        plt.show(block=False)

        return (
            True,
            f"Simulation completed {len(az_sweep)} points in {toc - tic:.2f} seconds.",
        )

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")
