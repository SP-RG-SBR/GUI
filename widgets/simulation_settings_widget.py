from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QGridLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QWidget,
)


class SimulationSettingsWidget(QWidget):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

        layout = QGridLayout(self)
        layout.setColumnStretch(1, 1)

        row = 0

        # ---------- Mesh ----------
        layout.addWidget(QLabel("Mesh"), row, 0)
        self.mesh_path_edit = QLineEdit()
        self.mesh_path_edit.setReadOnly(True)
        self.mesh_browse_button = QPushButton("Browse")
        self.mesh_browse_button.clicked.connect(self._browse_mesh)
        layout.addWidget(self.mesh_path_edit, row, 1)
        layout.addWidget(self.mesh_browse_button, row, 2)
        row += 1

        # ---------- Polarization ----------
        layout.addWidget(QLabel("Polarization"), row, 0)
        self.polarization_combo = QComboBox()
        self.polarization_combo.addItems(["HH", "VV", "HV", "VH"])
        layout.addWidget(self.polarization_combo, row, 1, 1, 2)
        row += 1

        # ---------- Angles ----------
        layout.addWidget(QLabel("Phi (Azimuth, deg)"), row, 0)
        self.phi_spin = QDoubleSpinBox()
        self.phi_spin.setRange(0.0, 360.0)
        self.phi_spin.setDecimals(2)
        self.phi_spin.setSingleStep(1.0)
        layout.addWidget(self.phi_spin, row, 1, 1, 2)
        row += 1

        layout.addWidget(QLabel("Theta (Elevation, deg)"), row, 0)
        self.theta_spin = QDoubleSpinBox()
        self.theta_spin.setRange(-90.0, 90.0)
        self.theta_spin.setDecimals(2)
        self.theta_spin.setSingleStep(1.0)
        layout.addWidget(self.theta_spin, row, 1, 1, 2)
        row += 1

        # ---------- Ray Tracing ----------
        layout.addWidget(QLabel("Rays / Wavelength"), row, 0)
        self.rays_per_wavelength_spin = QSpinBox()
        self.rays_per_wavelength_spin.setMinimum(1)
        layout.addWidget(self.rays_per_wavelength_spin, row, 1, 1, 2)
        row += 1

        layout.addWidget(QLabel("Max Bounces"), row, 0)
        self.max_bounces_spin = QSpinBox()
        self.max_bounces_spin.setMinimum(1)
        layout.addWidget(self.max_bounces_spin, row, 1, 1, 2)
        row += 1

        # ---------- Compute ----------
        layout.addWidget(QLabel("Use GPU"), row, 0)
        self.use_gpu_checkbox = QCheckBox("")
        layout.addWidget(self.use_gpu_checkbox, row, 1, 1, 2)
        row += 1

        # ---------- Frequency Sweep ----------
        layout.addWidget(QLabel("Frequency Start (Hz)"), row, 0)
        self.freq_start_spin = QDoubleSpinBox()
        self.freq_start_spin.setMinimum(0.0)
        self.freq_start_spin.setDecimals(3)
        layout.addWidget(self.freq_start_spin, row, 1, 1, 2)
        row += 1

        layout.addWidget(QLabel("Frequency Stop (Hz)"), row, 0)
        self.freq_stop_spin = QDoubleSpinBox()
        self.freq_stop_spin.setMinimum(0.0)
        self.freq_stop_spin.setDecimals(3)
        layout.addWidget(self.freq_stop_spin, row, 1, 1, 2)
        row += 1

        layout.addWidget(QLabel("Frequency Steps"), row, 0)
        self.freq_steps_spin = QSpinBox()
        self.freq_steps_spin.setMinimum(1)
        layout.addWidget(self.freq_steps_spin, row, 1, 1, 2)
        row += 1

        # Push everything up
        layout.setRowStretch(row, 1)

    def _browse_mesh(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Mesh File",
            "",
            "Mesh Files (*.stl *.obj);;STL Files (*.stl);;OBJ Files (*.obj)",
        )
        if file_path:
            self.mesh_path_edit.setText(file_path)

    def get_data(self) -> dict:
        return {
            "mesh": {"path": self.mesh_path_edit.text().strip()},
            "polarization": self.polarization_combo.currentText(),
            "angles": {
                "phi_deg": self.phi_spin.value(),
                "theta_deg": self.theta_spin.value(),
            },
            "ray_tracing": {
                "rays_per_wavelength": self.rays_per_wavelength_spin.value(),
                "max_bounces": self.max_bounces_spin.value(),
            },
            "compute": {"use_gpu": self.use_gpu_checkbox.isChecked()},
            "frequency_sweep": {
                "start_hz": self.freq_start_spin.value(),
                "stop_hz": self.freq_stop_spin.value(),
                "steps": self.freq_steps_spin.value(),
            },
        }
