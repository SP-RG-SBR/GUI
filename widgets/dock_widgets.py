from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QDockWidget, QFrame, QScrollArea, QVBoxLayout, QWidget

from model.project import get_project
from widgets.project_panel_widget import ProjectPanelWidget
from widgets.properties_widget import PropertiesWidget
from widgets.scene_tree_widget import SceneTreeWidget
from widgets.simulation_settings_widget import SimulationSettingsWidget
from widgets.terminal_widget import TerminalWidget


class BaseDockWidget(QDockWidget):
    DEFAULT_MIN_WIDTH = 200
    DEFAULT_MIN_HEIGHT = 150

    def __init__(self, title: str, parent=None) -> None:
        super().__init__(title, parent)

        self.setObjectName(title)
        self.setAllowedAreas(
            Qt.DockWidgetArea.LeftDockWidgetArea
            | Qt.DockWidgetArea.RightDockWidgetArea
            | Qt.DockWidgetArea.BottomDockWidgetArea
        )

        self.setMinimumWidth(self.DEFAULT_MIN_WIDTH)
        self.setMinimumHeight(self.DEFAULT_MIN_HEIGHT)

        # Main frame inside the dock
        self.frame = QFrame()
        self.frame.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame.setFrameShadow(QFrame.Shadow.Raised)
        self.frame.setLineWidth(1)

        # Scroll area inside the frame
        self.scroll_area = QScrollArea(self.frame)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll_area.setContentsMargins(0, 0, 0, 0)

        # Widget that will hold your actual content
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(0)
        self.scroll_area.setWidget(self.content_widget)

        # Layout for the frame
        self.frame_layout = QVBoxLayout(self.frame)
        self.frame_layout.setContentsMargins(0, 0, 0, 0)
        self.frame_layout.addWidget(self.scroll_area)

        # Wrapper layout for the dock
        self.wrapper_layout = QVBoxLayout()
        self.wrapper_layout.setContentsMargins(0, 0, 0, 0)
        self.wrapper_layout.addWidget(self.frame)

        self.wrapper_widget = QWidget()
        self.wrapper_widget.setLayout(self.wrapper_layout)
        self.setWidget(self.wrapper_widget)


class SceneDock(BaseDockWidget):
    def __init__(self, parent=None):
        super().__init__("Scene", parent)

        self.scene_tree = SceneTreeWidget(self.frame)
        self.content_layout.addWidget(self.scene_tree)

    def update(self):
        self.scene_tree.reload()


class PropertiesDock(BaseDockWidget):
    def __init__(self, parent=None):
        super().__init__("Properties", parent)

        self.properties_widget = PropertiesWidget(self.frame)
        self.content_layout.addWidget(self.properties_widget)


class SimulationSettingsDock(BaseDockWidget):
    def __init__(self, parent=None):
        super().__init__("Simulation Settings", parent)
        self.content_layout.addWidget(SimulationSettingsWidget(self.frame))


class ProjectDock(BaseDockWidget):
    def __init__(self, parent=None):
        super().__init__("Project", parent)

        self.project_panel = ProjectPanelWidget(
            str(Path(get_project().project_dir) / "Assets"), self.frame
        )

        self.content_layout.addWidget(self.project_panel)

    def update(self):
        self.project_panel.reload()


class ConsoleDock(BaseDockWidget):
    command_executed = Signal()

    def __init__(self, parent=None):
        super().__init__("Console", parent)
        self.terminal = TerminalWidget(self.frame)
        self.terminal.command_executed.connect(self.command_executed.emit)
        self.content_layout.addWidget(self.terminal)
