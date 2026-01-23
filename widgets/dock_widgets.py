from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDockWidget, QFrame, QVBoxLayout, QWidget

from widgets.project_panel_widget import ProjectPanelWidget
from widgets.simulation_params_groupbox import SimulationParametersGroupBox


class BaseDockWidget(QDockWidget):
    def __init__(self, title: str, parent=None) -> None:
        super().__init__(title, parent)

        self.setObjectName(title)
        self.setAllowedAreas(
            Qt.DockWidgetArea.LeftDockWidgetArea
            | Qt.DockWidgetArea.RightDockWidgetArea
            | Qt.DockWidgetArea.BottomDockWidgetArea
        )

        self.frame = QFrame()
        self.frame.setFrameShape(QFrame.Shape.StyledPanel)
        self.frame.setFrameShadow(QFrame.Shadow.Raised)
        self.frame.setLineWidth(1)

        self.wrapper_layout = QVBoxLayout()
        self.wrapper_layout.setContentsMargins(4, 4, 4, 4)
        self.wrapper_layout.addWidget(self.frame)

        self.wrapper_widget = QWidget()
        self.setWidget(self.wrapper_widget)
        self.wrapper_widget.setLayout(self.wrapper_layout)


class SceneDock(BaseDockWidget):
    def __init__(self, parent=None):
        super().__init__("Scene", parent)


class PropertiesDock(BaseDockWidget):
    def __init__(self, parent=None):
        super().__init__("Properties", parent)
        self.frame_layout = QVBoxLayout()
        self.frame.setLayout(self.frame_layout)
        self.frame_layout.addWidget(SimulationParametersGroupBox(self.frame))


class ProjectDock(BaseDockWidget):
    def __init__(self, parent=None):
        super().__init__("Project", parent)

        self.frame_layout = QVBoxLayout()
        self.frame.setLayout(self.frame_layout)
        self.frame_layout.addWidget(
            ProjectPanelWidget(
                Path("../projects/project1/Assets").as_posix(), self.frame
            )
        )


class ConsoleDock(BaseDockWidget):
    def __init__(self, parent=None):
        super().__init__("Console", parent)
