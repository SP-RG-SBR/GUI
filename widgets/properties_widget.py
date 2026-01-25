from PySide6.QtCore import Qt
from PySide6.QtWidgets import QGridLayout, QLabel, QLineEdit, QWidget


class ReadOnlyLineEdit(QLineEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.setFixedWidth(80)


class PropertiesWidget(QWidget):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

        layout = QGridLayout(self)
        layout.setColumnStretch(1, 0)
        layout.setColumnStretch(3, 0)
        layout.setColumnStretch(5, 0)
        layout.setColumnStretch(7, 1)  # absorb extra space

        row = 0

        # ---------- Object Name ----------
        layout.addWidget(QLabel("Object Name"), row, 0)
        self.name_edit = QLineEdit()
        self.name_edit.setReadOnly(True)
        layout.addWidget(self.name_edit, row, 2, 1, 5)

        layout.setColumnStretch(7, 1)
        row += 2  # visual spacing

        # ---------- Translation ----------
        layout.addWidget(QLabel("Translation"), row, 0)

        layout.addWidget(QLabel("X"), row, 1)
        self.tx = ReadOnlyLineEdit()
        layout.addWidget(self.tx, row, 2)

        layout.addWidget(QLabel("Y"), row, 3)
        self.ty = ReadOnlyLineEdit()
        layout.addWidget(self.ty, row, 4)

        layout.addWidget(QLabel("Z"), row, 5)
        self.tz = ReadOnlyLineEdit()
        layout.addWidget(self.tz, row, 6)

        layout.addWidget(QLabel("m"), row, 7)
        row += 2

        # ---------- Rotation ----------
        layout.addWidget(QLabel("Rotation"), row, 0)

        layout.addWidget(QLabel("X"), row, 1)
        self.rx = ReadOnlyLineEdit()
        layout.addWidget(self.rx, row, 2)

        layout.addWidget(QLabel("Y"), row, 3)
        self.ry = ReadOnlyLineEdit()
        layout.addWidget(self.ry, row, 4)

        layout.addWidget(QLabel("Z"), row, 5)
        self.rz = ReadOnlyLineEdit()
        layout.addWidget(self.rz, row, 6)

        layout.addWidget(QLabel("deg"), row, 7)
        row += 2

        # ---------- Scale ----------
        layout.addWidget(QLabel("Scale"), row, 0)

        layout.addWidget(QLabel("X"), row, 1)
        self.sx = ReadOnlyLineEdit()
        layout.addWidget(self.sx, row, 2)

        layout.addWidget(QLabel("Y"), row, 3)
        self.sy = ReadOnlyLineEdit()
        layout.addWidget(self.sy, row, 4)

        layout.addWidget(QLabel("Z"), row, 5)
        self.sz = ReadOnlyLineEdit()
        layout.addWidget(self.sz, row, 6)

        row += 1
        layout.setRowStretch(row, 1)

    # ---------- Update API ----------
    def set_object_name(self, name: str):
        self.name_edit.setText(name)

    def set_translation(self, x: float, y: float, z: float):
        self.tx.setText(f"{x:.3f}")
        self.ty.setText(f"{y:.3f}")
        self.tz.setText(f"{z:.3f}")

    def set_rotation(self, x: float, y: float, z: float):
        self.rx.setText(f"{x:.2f}")
        self.ry.setText(f"{y:.2f}")
        self.rz.setText(f"{z:.2f}")

    def set_scale(self, x: float, y: float, z: float):
        self.sx.setText(f"{x:.3f}")
        self.sy.setText(f"{y:.3f}")
        self.sz.setText(f"{z:.3f}")
