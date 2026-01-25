import os
from pathlib import Path

import numpy as np
from PySide6.QtCore import QSize
from PySide6.QtGui import QIcon, QKeySequence, QShortcut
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
        layout.addWidget(self.toolbar)

        self.plotter = QtInteractor(self)
        self.plotter.set_background("#0a0a0a", top="#696969")
        layout.addWidget(self.plotter)

        self.selected_mesh = None
        self.enable_mesh_selection()

        self.import_button = QPushButton("Import CAD")
        # self.import_button.hide()
        self.import_button.clicked.connect(self.on_import_cad)
        layout.addWidget(self.import_button)

        self.corner_axis = self.plotter.add_axes(line_width=2, labels_off=False)
        self.origin_axes = self.plotter.add_axes_at_origin(
            line_width=2, labels_off=True
        )

        self.toggle_axes_button = self._create_toolbutton(
            "assets/axis-three.svg", "Toggle Origin Axis", checkable=True, checked=True
        )
        self.toggle_axes_button.toggled.connect(self.toggle_axes)
        self.toolbar.addWidget(self.toggle_axes_button)

        self.translate_button = self._create_toolbutton(
            "assets/translate.svg", "Translate selected mesh"
        )
        self.translate_button.clicked.connect(self.on_translate_mesh)
        self.toolbar.addWidget(self.translate_button)

        self.rotate_button = self._create_toolbutton(
            "assets/rotate.svg", "Rotate selected mesh"
        )
        self.rotate_button.clicked.connect(self.on_rotate_mesh)
        self.toolbar.addWidget(self.rotate_button)

        self.scale_button = self._create_toolbutton(
            "assets/scale.svg", "Scale selected mesh"
        )
        self.scale_button.clicked.connect(self.on_scale_mesh)
        self.toolbar.addWidget(self.scale_button)

        self._update_mesh_buttons()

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

        self.view_iso()

    def _create_toolbutton(
        self, icon_path: str, tooltip: str, checkable=False, checked=False
    ):
        btn = QToolButton()
        btn.setIcon(QIcon(Path(icon_path).as_posix()))
        btn.setIconSize(QSize(32, 32))
        btn.setToolTip(tooltip)
        btn.setCheckable(checkable)
        btn.setChecked(checked)
        btn.setFixedSize(48, 48)
        btn.setStyleSheet("QToolButton { padding: 0px; margin: 0px; }")
        return btn

    def _update_mesh_buttons(self):
        enabled = self.selected_mesh is not None
        self.scale_button.setEnabled(enabled)
        self.translate_button.setEnabled(enabled)
        self.rotate_button.setEnabled(enabled)

    def _reset_view_to_iso(self):
        self.view_iso()
        self.plotter.reset_camera()
        self.plotter.render()

    def enable_mesh_selection(self):
        def _callback(picked):
            self.selected_mesh = picked
            self._update_mesh_buttons()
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
        if not file_path:
            return
        try:
            mesh = load_cad_model(file_path)
            self.plotter.add_mesh(mesh)
            self._reset_view_to_iso()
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
        direction /= np.linalg.norm(direction)
        axis_vector = np.array(axis_vector)
        axis_vector /= np.linalg.norm(axis_vector)
        return np.dot(direction, axis_vector) > 0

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
        self.plotter.camera_position = [
            eye.tolist(),
            [0, 0, 0],
            up_map[axis.lower()].tolist(),
        ]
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
        self._reset_view_to_iso()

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
        self._reset_view_to_iso()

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
        self._reset_view_to_iso()

    def scale_selected_mesh(self, sx=1.0, sy=1.0, sz=1.0):
        scale_mesh(self.selected_mesh, sx, sy, sz)
        self.plotter.render()

    def translate_selected_mesh(self, tx=0.0, ty=0.0, tz=0.0):
        translate_mesh(self.selected_mesh, tx, ty, tz)
        self.plotter.render()

    def rotate_selected_mesh(self, angle_degrees=0.0, axis="x"):
        rotate_mesh(self.selected_mesh, angle_degrees, axis)
        self.plotter.render()
