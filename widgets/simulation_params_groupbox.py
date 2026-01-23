from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QGroupBox,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)


class _SimulationParametersGroupBox(QGroupBox):
    """
    Internal group box containing the actual controls.
    """

    def __init__(self, parent: QWidget | None = None):
        super().__init__("Simulation Parameters", parent)

        layout = QGridLayout(self)
        layout.setColumnStretch(1, 1)

        row = 0

        # --- Mesh ---
        layout.addWidget(QLabel("Mesh"), row, 0)

        self.mesh_path_edit = QLineEdit()
        self.mesh_browse_button = QPushButton("Browse")
        self.mesh_browse_button.clicked.connect(self._browse_mesh)

        layout.addWidget(self.mesh_path_edit, row, 1)
        layout.addWidget(self.mesh_browse_button, row, 2)

        row += 1

        # --- Polarization ---
        layout.addWidget(QLabel("Polarization"), row, 0)

        self.polarization_combo = QComboBox()
        self.polarization_combo.addItems(["HH", "VV", "HV", "VH"])

        layout.addWidget(self.polarization_combo, row, 1, 1, 2)

        row += 1

        # --- Phi ---
        layout.addWidget(QLabel("Phi (Azimuth, deg)"), row, 0)

        self.phi_spin = QDoubleSpinBox()
        self.phi_spin.setRange(0.0, 360.0)
        self.phi_spin.setDecimals(2)
        self.phi_spin.setSingleStep(1.0)

        layout.addWidget(self.phi_spin, row, 1, 1, 2)

        row += 1

        # --- Theta ---
        layout.addWidget(QLabel("Theta (Elevation, deg)"), row, 0)

        self.theta_spin = QDoubleSpinBox()
        self.theta_spin.setRange(-90.0, 90.0)
        self.theta_spin.setDecimals(2)
        self.theta_spin.setSingleStep(1.0)

        layout.addWidget(self.theta_spin, row, 1, 1, 2)

        row += 1

        # --- Rays per wavelength ---
        layout.addWidget(QLabel("Rays / Wavelength"), row, 0)

        self.rays_per_wavelength_spin = QSpinBox()
        self.rays_per_wavelength_spin.setMinimum(1)

        layout.addWidget(self.rays_per_wavelength_spin, row, 1, 1, 2)

        row += 1

        # --- Max bounces ---
        layout.addWidget(QLabel("Max Bounces"), row, 0)

        self.max_bounces_spin = QSpinBox()
        self.max_bounces_spin.setMinimum(1)

        layout.addWidget(self.max_bounces_spin, row, 1, 1, 2)

        row += 1

        # --- GPU ---
        layout.addWidget(QLabel("Use GPU"), row, 0)

        self.use_gpu_checkbox = QCheckBox("Enable GPU Acceleration")
        layout.addWidget(self.use_gpu_checkbox, row, 1, 1, 2)

        row += 1

        # --- Frequency Sweep ---
        layout.addWidget(QLabel("Frequency Sweep (Hz)"), row, 0, Qt.AlignTop)

        self.freq_start_spin = QDoubleSpinBox()
        self.freq_start_spin.setMinimum(0.0)
        self.freq_start_spin.setDecimals(3)

        self.freq_stop_spin = QDoubleSpinBox()
        self.freq_stop_spin.setMinimum(0.0)
        self.freq_stop_spin.setDecimals(3)

        self.freq_steps_spin = QSpinBox()
        self.freq_steps_spin.setMinimum(1)

        layout.addWidget(QLabel("Start"), row, 1)
        layout.addWidget(self.freq_start_spin, row, 2)

        row += 1
        layout.addWidget(QLabel("Stop"), row, 1)
        layout.addWidget(self.freq_stop_spin, row, 2)

        row += 1
        layout.addWidget(QLabel("Steps"), row, 1)
        layout.addWidget(self.freq_steps_spin, row, 2)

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
            "mesh": {
                "path": self.mesh_path_edit.text().strip(),
            },
            "polarization": self.polarization_combo.currentText(),
            "angles": {
                "phi_deg": self.phi_spin.value(),
                "theta_deg": self.theta_spin.value(),
            },
            "ray_tracing": {
                "rays_per_wavelength": self.rays_per_wavelength_spin.value(),
                "max_bounces": self.max_bounces_spin.value(),
            },
            "compute": {
                "use_gpu": self.use_gpu_checkbox.isChecked(),
            },
            "frequency_sweep": {
                "start_hz": self.freq_start_spin.value(),
                "stop_hz": self.freq_stop_spin.value(),
                "steps": self.freq_steps_spin.value(),
            },
        }


class SimulationParametersGroupBox(QWidget):
    """
    Scrollable version of SimulationParametersGroupBox.
    This is the class you use in layouts.
    """

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

        self._groupbox = _SimulationParametersGroupBox()

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.addWidget(self._groupbox)
        container_layout.addStretch()

        scroll.setWidget(container)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(scroll)

    def get_data(self) -> dict:
        return self._groupbox.get_data()
