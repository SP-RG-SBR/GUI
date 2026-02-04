from pathlib import Path
from uuid import uuid4

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from model.project import Project, load_project, save_project, set_project
from model.scene import Scene
from model.simulation_settings import SimulationSettings


class ProjectDialog(QDialog):
    project_selected = Signal(Project)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Select Project")
        self.setModal(True)
        self.setMinimumWidth(400)

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Select an existing project or create a new one."))

        # --- New Project ---
        new_layout = QHBoxLayout()
        self.new_path_edit = QLineEdit()
        self.new_path_edit.setPlaceholderText("New project directory")
        new_browse_btn = QPushButton("Browse...")
        new_browse_btn.clicked.connect(self.browse_new_directory)
        new_layout.addWidget(self.new_path_edit)
        new_layout.addWidget(new_browse_btn)

        new_project_btn = QPushButton("Create New Project")
        new_project_btn.clicked.connect(self.create_new_project)

        layout.addLayout(new_layout)
        layout.addWidget(new_project_btn)

        # --- Open Project ---
        open_layout = QHBoxLayout()
        self.open_path_edit = QLineEdit()
        self.open_path_edit.setPlaceholderText("Existing project directory")
        open_browse_btn = QPushButton("Browse...")
        open_browse_btn.clicked.connect(self.browse_open_directory)
        open_layout.addWidget(self.open_path_edit)
        open_layout.addWidget(open_browse_btn)

        open_project_btn = QPushButton("Open Project")
        open_project_btn.clicked.connect(self.open_existing_project)

        layout.addLayout(open_layout)
        layout.addWidget(open_project_btn)

    def browse_new_directory(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Project Folder")
        if folder:
            self.new_path_edit.setText(folder)

    def create_new_project(self):
        folder = self.new_path_edit.text().strip()
        if not folder:
            QMessageBox.warning(
                self, "Error", "Please specify a folder for the new project."
            )
            return

        project_dir = Path(folder).resolve()
        assets_dir = project_dir / "Assets"
        assets_dir.mkdir(parents=True, exist_ok=True)

        project = Project(
            project_dir=project_dir.as_posix(),
            current_dir=assets_dir.relative_to(project_dir).as_posix(),
            assets=[],
            scene=Scene(uuid=str(uuid4()), name="New Scene", models=[]),
            simulation_settings=SimulationSettings(
                polarizations=[],
                phi_start=0,
                phi_stop=360,
                phi_steps=1,
                theta=0,
                freq_start=5,
                freq_stop=7,
                freq_steps=801,
                ground_plane=False,
                use_gpu=False,
                rays_per_wavelength=3,
                max_bounces=3,
            ),
        )

        set_project(project)
        save_project(project, project_dir / "project.json")
        self.project_selected.emit(project)
        self.accept()

    def browse_open_directory(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Project Folder")
        if folder:
            self.open_path_edit.setText(folder)

    def open_existing_project(self):
        folder = self.open_path_edit.text().strip()
        if not folder:
            QMessageBox.warning(
                self, "Error", "Please specify the project folder to open."
            )
            return

        project_dir = Path(folder).resolve()
        project_file = project_dir / "project.json"
        if not project_file.exists():
            QMessageBox.warning(
                self, "Error", f"No project.json found in {project_dir}"
            )
            return

        project = load_project(project_file)
        set_project(project)
        self.project_selected.emit(project)
        self.accept()
