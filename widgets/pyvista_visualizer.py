import os
from pathlib import Path

import numpy as np
from PySide6.QtCore import QSize
from PySide6.QtGui import QIcon, QKeySequence, QShortcut, Qt
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QInputDialog,
    QMessageBox,
    QPushButton,
    QToolBar,
    QToolButton,
    QVBoxLayout,
)
from pyvistaqt import QtInteractor

from controller.cad import load_cad_model, rotate_mesh, scale_mesh, translate_mesh

os.environ["QT_API"] = "pyside6"


class PyVistaVisualizer(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)

        self._threads = set()

        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setFrameShadow(QFrame.Shadow.Raised)
        self.setLineWidth(1)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)

        self.toolbar = QToolBar("Visualizer Toolbar", self)
        self.toolbar.setContentsMargins(0, 0, 0, 0)
        self.toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        self.toolbar.setIconSize(QSize(32, 32))
        layout.addWidget(self.toolbar)

        self.plotter = QtInteractor(self)
        layout.addWidget(self.plotter)
        self.selected_mesh = None

        self.enable_mesh_selection()

        self.import_button = QPushButton("Import CAD")
        self.import_button.clicked.connect(self.on_import_cad)
        layout.addWidget(self.import_button)

        self.corner_axis = self.plotter.add_axes(line_width=2, labels_off=False)
        self.origin_axes = self.plotter.add_axes_at_origin(
            line_width=2, labels_off=True
        )

        self.toggle_axes_button = QToolButton()
        self.toggle_axes_button.setIcon(QIcon(Path("assets/axis-three.svg").as_posix()))
        self.toggle_axes_button.setIconSize(QSize(32, 32))
        self.toggle_axes_button.setCheckable(True)
        self.toggle_axes_button.setChecked(True)
        self.toggle_axes_button.setToolTip("Toggle Origin Axis")
        self.toggle_axes_button.toggled.connect(self.toggle_axes)
        self.toolbar.addWidget(self.toggle_axes_button)

        self.translate_button = QToolButton()
        self.translate_button.setIcon(QIcon(Path("assets/translate.svg").as_posix()))
        self.translate_button.setToolTip("Translate selected mesh")
        self.translate_button.clicked.connect(self.on_translate_mesh)
        self.toolbar.addWidget(self.translate_button)

        self.rotate_button = QToolButton()
        self.rotate_button.setIcon(QIcon(Path("assets/rotate.svg").as_posix()))
        self.rotate_button.setToolTip("Rotate selected mesh")
        self.rotate_button.clicked.connect(self.on_rotate_mesh)
        self.toolbar.addWidget(self.rotate_button)

        self.scale_button = QToolButton()
        self.scale_button.setIcon(QIcon(Path("assets/scale.svg").as_posix()))
        self.scale_button.setToolTip("Scale selected mesh")
        self.scale_button.clicked.connect(self.on_scale_mesh)
        self.toolbar.addWidget(self.scale_button)

        QShortcut(QKeySequence("X"), self).activated.connect(
            lambda: self.view_axis("x")
        )
        QShortcut(QKeySequence("Y"), self).activated.connect(
            lambda: self.view_axis("y")
        )
        QShortcut(QKeySequence("Z"), self).activated.connect(
            lambda: self.view_axis("z")
        )
        QShortcut(QKeySequence("I"), self).activated.connect(self.view_iso)

        # Keep this as the last command to finalize the camera position to a good starting spot
        self.view_iso()

    def enable_mesh_selection(self):
        def _callback(picked):
            if picked is None:
                return

            self.selected_mesh = picked

            self.plotter.render()

        self.plotter.enable_mesh_picking(
            callback=_callback, left_clicking=True, use_actor=False, show_message=False
        )

    def on_import_cad(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Mesh File",
            "",
            "Mesh Files (*.stl *.obj);;STL Files (*.stl);;OBJ Files (*.obj)",
        )

        if file_path == "" or file_path is None:
            return
        try:
            mesh = load_cad_model(file_path)
            self.plotter.add_mesh(mesh)
            self.plotter.reset_camera()
            self.plotter.render()
        except Exception as e:
            QMessageBox.critical(
                self, "Error loading CAD model", str(e), QMessageBox.StandardButton.Ok
            )

    def toggle_axes(self, show: bool):
        if self.origin_axes:
            self.origin_axes.SetVisibility(show)
        self.plotter.render()

    def flip_axis(self):
        eye, focal, up = self.plotter.camera_position
        eye_flipped = [2 * focal[i] - eye[i] for i in range(3)]
        self.plotter.camera_position = [eye_flipped, focal, up]

    def is_looking_along(self, axis_vector):
        eye, focal, _ = self.plotter.camera_position
        direction = np.array(focal) - np.array(eye)
        direction = direction / np.linalg.norm(direction)
        axis_vector = np.array(axis_vector)
        axis_vector = axis_vector / np.linalg.norm(axis_vector)
        dot = np.dot(direction, axis_vector)
        return dot > 0

    def view_axis(self, axis: str):
        axis_map = {
            "x": np.array([1, 0, 0]),
            "y": np.array([0, 1, 0]),
            "z": np.array([0, 0, 1]),
        }

        up_map = {
            "x": np.array([0, 0, 1]),
            "y": np.array([0, 0, 1]),
            "z": np.array([0, 1, 0]),
        }

        axis_vec = axis_map.get(axis.lower())
        if axis_vec is None:
            return

        bounds = np.array(self.plotter.bounds).reshape(3, 2)
        eye_distance = 1.5 * np.linalg.norm(bounds[:, 1] - bounds[:, 0])

        if self.is_looking_along(axis_vec):
            axis_vec = -axis_vec

        eye = axis_vec * eye_distance
        focal = np.array([0, 0, 0])
        up = up_map[axis.lower()]

        self.plotter.camera_position = [eye.tolist(), focal.tolist(), up.tolist()]
        self.plotter.render()

    def view_iso(self):
        self.plotter.camera_position = "iso"
        self.plotter.render()

    def on_scale_mesh(self):
        if self.selected_mesh is None:
            return
        sx, ok1 = QInputDialog.getDouble(
            self, "Scale Mesh", "Scale X:", 1.0, 0.01, 1000.0, 2
        )
        if not ok1:
            return
        sy, ok2 = QInputDialog.getDouble(
            self, "Scale Mesh", "Scale Y:", 1.0, 0.01, 1000.0, 2
        )
        if not ok2:
            return
        sz, ok3 = QInputDialog.getDouble(
            self, "Scale Mesh", "Scale Z:", 1.0, 0.01, 1000.0, 2
        )
        if not ok3:
            return
        self.scale_selected_mesh(sx, sy, sz)

    def on_translate_mesh(self):
        if self.selected_mesh is None:
            return
        tx, ok1 = QInputDialog.getDouble(
            self, "Translate Mesh", "Translate X:", 0.0, -1000.0, 1000.0, 2
        )
        if not ok1:
            return
        ty, ok2 = QInputDialog.getDouble(
            self, "Translate Mesh", "Translate Y:", 0.0, -1000.0, 1000.0, 2
        )
        if not ok2:
            return
        tz, ok3 = QInputDialog.getDouble(
            self, "Translate Mesh", "Translate Z:", 0.0, -1000.0, 1000.0, 2
        )
        if not ok3:
            return
        self.translate_selected_mesh(tx, ty, tz)

    def on_rotate_mesh(self):
        if self.selected_mesh is None:
            return
        angle, ok1 = QInputDialog.getDouble(
            self, "Rotate Mesh", "Angle (degrees):", 0.0, -360.0, 360.0, 2
        )
        if not ok1:
            return
        axis, ok2 = QInputDialog.getItem(
            self, "Rotate Mesh", "Axis:", ["X", "Y", "Z"], 0, False
        )
        if not ok2:
            return
        self.rotate_selected_mesh(angle, axis.lower())

    def scale_selected_mesh(self, sx=1.0, sy=1.0, sz=1.0):
        scale_mesh(self.selected_mesh, sx, sy, sz)
        self.plotter.render()

    def translate_selected_mesh(self, tx=0.0, ty=0.0, tz=0.0):
        translate_mesh(self.selected_mesh, tx, ty, tz)
        self.plotter.render()

    def rotate_selected_mesh(self, angle_degrees=0.0, axis="x"):
        rotate_mesh(self.selected_mesh, angle_degrees, axis)
        self.plotter.render()
