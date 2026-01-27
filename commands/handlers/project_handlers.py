from pathlib import Path
from uuid import uuid4

from commands.handlers.base_handler import CommandHandler
from model.project import (
    Project,
    get_project,
    load_project,
    save_project,
    set_project,
)
from model.scene import Scene
from model.simulation_settings import SimulationSettings


class NewProjectHandler(CommandHandler):
    """
    Create a new project at a given path.
    """

    def do(self) -> tuple[bool, str]:
        project_path = Path(self.args.path).resolve()

        if project_path.exists() and any(project_path.iterdir()):
            return False, f"Directory '{project_path}' already exists and is not empty."

        project_path.mkdir(parents=True, exist_ok=True)

        assets_dir = project_path / "Assets"
        assets_dir.mkdir(exist_ok=True)

        project = Project(
            project_dir=project_path.as_posix(),
            current_dir=assets_dir.relative_to(project_path).as_posix(),
            assets=[],
            scene=Scene(
                uuid=str(uuid4()),
                name="New Scene",
                models=[],
            ),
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

        set_project(project)
        save_project(project, project_path / "project.json")

        return True, f"New project created at '{project_path}'."

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")


class OpenProjectHandler(CommandHandler):
    """
    Open an existing project directory.
    """

    def do(self) -> tuple[bool, str]:
        project_dir = Path(self.args.path).resolve()
        project_file = project_dir / "project.json"

        if not project_file.exists():
            return False, f"No project.json found in '{project_dir}'."

        project = load_project(project_file)
        set_project(project)

        return True, f"Opened project at '{project_dir}'."

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")


class SaveProjectHandler(CommandHandler):
    """
    Save the current project. Optionally supports save-as.
    """

    def do(self) -> tuple[bool, str]:
        project = get_project()

        if self.args.path:
            save_path = Path(self.args.path).resolve()
            if save_path.is_dir():
                save_path = save_path / "project.json"
        else:
            save_path = Path(project.project_dir) / "project.json"

        save_project(project, save_path)

        return True, f"Project saved to '{save_path}'."

    def undo(self) -> tuple[bool, str]:
        return (False, "Not Implemented")
