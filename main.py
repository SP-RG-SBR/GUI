import sys
from pathlib import Path
from uuid import uuid4

from PySide6.QtWidgets import QApplication, QStyleFactory
from qt_material import apply_stylesheet

from model.project import Project, set_project
from model.scene import Scene
from model.simulation_settings import SimulationSettings
from widgets.main_window import MainWindow


def create_app() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    app.setStyle(QStyleFactory.create("Fusion"))

    # Light themes require invert_second
    extra = {"density_scale": "-2"}
    apply_stylesheet(app, theme="dark_red.xml", extra=extra)

    return app


def main() -> int:
    app = create_app()
    project_dir = Path("../projects/project1").resolve()
    current_dir = project_dir.joinpath("Assets").relative_to(project_dir)
    set_project(
        Project(
            project_dir=project_dir.as_posix(),
            current_dir=current_dir.as_posix(),
            assets=[],
            scene=Scene(uuid=str(uuid4()), name="New Scene", models=[]),
            simulation_settings=SimulationSettings(
                polarizations=[],
                phi=80.0,
                theta=15.0,
                rays_per_wavelength=2,
                max_bounces=2,
                use_gpu=False,
                freq_start=5,
                freq_stop=7,
                freq_steps=801,
            ),
        )
    )

    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
