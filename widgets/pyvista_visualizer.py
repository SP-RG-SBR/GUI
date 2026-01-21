import os

import pyvista as pv
from PySide6.QtWidgets import QFrame, QToolBar, QVBoxLayout
from pyvistaqt import QtInteractor

os.environ["QT_API"] = "pyside6"


class PyVistaVisualizer(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setFrameShadow(QFrame.Shadow.Raised)
        self.setLineWidth(1)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.toolbar = QToolBar("Visualizer Toolbar", self)
        layout.addWidget(self.toolbar)

        self.plotter = QtInteractor(self)
        layout.addWidget(self.plotter)

        sphere = pv.Sphere()
        self.plotter.add_mesh(sphere, color="tomato")
        self.plotter.reset_camera()

        self.axes_actor = self.plotter.add_axes(
            line_width=2, labels_off=False, color="white"
        )
