from PySide6.QtCore import Qt
from PySide6.QtWidgets import QMainWindow

from widgets.central_widget import CentralWidget
from widgets.dock_widgets import (
    ConsoleDock,
    ProjectDock,
    PropertiesDock,
    SceneDock,
    SimulationSettingsDock,
)
from widgets.menu_bar import AppMenuBar


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("SBR GUI")
        self.resize(1200, 800)

        self._setup_central_widget()
        self._setup_menu_bar()
        self._setup_docks()
        self._set_default_dock_sizes()
        self._setup_view_menu()

    def _setup_central_widget(self) -> None:
        self.central_widget = CentralWidget(self)
        self.setCentralWidget(self.central_widget)

    def _setup_menu_bar(self) -> None:
        self.menu_bar = AppMenuBar(self)
        self.setMenuBar(self.menu_bar)

    def _setup_docks(self) -> None:
        self.scene_dock = SceneDock(self)
        self.properties_dock = PropertiesDock(self)
        self.simulation_settings_dock = SimulationSettingsDock(self)
        self.project_dock = ProjectDock(self)
        self.console_dock = ConsoleDock(self)

        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.scene_dock)
        self.splitDockWidget(
            self.scene_dock, self.properties_dock, Qt.Orientation.Vertical
        )
        self.addDockWidget(
            Qt.DockWidgetArea.RightDockWidgetArea, self.simulation_settings_dock
        )
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, self.project_dock)
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, self.console_dock)
        self.setCorner(Qt.Corner.BottomLeftCorner, Qt.DockWidgetArea.LeftDockWidgetArea)

        self.tabifyDockWidget(self.project_dock, self.console_dock)
        self.project_dock.raise_()

        self.console_dock.command_executed.connect(self.project_dock.update)
        self.console_dock.command_executed.connect(self.scene_dock.update)
        self.console_dock.command_executed.connect(self.central_widget.update)

    def _set_default_dock_sizes(self) -> None:
        self.resizeDocks(
            [self.scene_dock, self.simulation_settings_dock],
            [300, 400],
            Qt.Orientation.Horizontal,
        )

        self.resizeDocks(
            [self.scene_dock, self.properties_dock],
            [500, 300],
            Qt.Orientation.Vertical,
        )

    def _setup_view_menu(self) -> None:
        view_menu = self.menu_bar.view_menu

        for dock in [
            self.scene_dock,
            self.properties_dock,
            self.simulation_settings_dock,
            self.project_dock,
            self.console_dock,
        ]:
            action = dock.toggleViewAction()
            action.setText(dock.windowTitle())
            view_menu.addAction(action)
