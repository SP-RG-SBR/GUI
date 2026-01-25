import time
import matplotlib.pyplot as plt
import numpy as np
from po_solver.POSolver import Polarization, POSolver


from commands.handlers.base_handler import CommandHandler


class StartSimulationHandler(CommandHandler):
    def do(self) -> tuple[bool, str]:
        print("Starting simulation...")
        self.scene_id = self.args.scene_id
        self.azimuth = self.args.azimuth
        self.elevation = self.args.elevation
        self.frequency = self.args.frequency * 1e9  # Convert GHz to Hz
        self.rays_per_wavelength = self.args.rays_per_wavelength
        self.max_bounces = self.args.max_bounces

        filename = r"C:\Users\spoly\Desktop\Code\ALGS-PYTHON\geometries\dihedral.obj"

        solver = POSolver()
        solver.load_mesh(filename)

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

        az_range = np.arange(0, 360, 1)
        az_rad = []
        arr = []
        (line,) = ax.plot([], [], color="blue", linewidth=2)

        tic = time.time()

        for a in az_range:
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
            arr.append(rcs_val)

            line.set_data(az_rad, arr)
            ax.relim()
            ax.autoscale_view()
            plt.pause(0.01)

        toc = time.time()
        plt.ioff()
        plt.show(block=False)

        return (
            True,
            f"Simulation completed in {toc - tic:.2f} seconds for scene: {self.scene_id}",
        )

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")
