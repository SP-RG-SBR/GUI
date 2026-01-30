from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QDoubleSpinBox,
    QGridLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QWidget,
    QVBoxLayout,
)
from .checkable_combo_widget import CheckableComboBox


class SimulationSettingsWidget(QWidget):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        grid_layout = QGridLayout()
        grid_layout.setColumnStretch(1, 1)

        row = 0

        # ---------- Polarization ----------
        grid_layout.addWidget(QLabel("Polarization"), row, 0)
        self.polarization_combo = CheckableComboBox()
        self.polarization_combo.setEditable(True)
        self.polarization_combo.lineEdit().setReadOnly(True)
        self.polarization_combo.addItems(["HH", "VV", "HV", "VH"])
        self.polarization_combo.model().item(0).setCheckState(Qt.CheckState.Checked)

        grid_layout.addWidget(self.polarization_combo, row, 1, 1, 2)
        row += 1

        # ---------- Angles ----------
        grid_layout.addWidget(QLabel("Phi Start (deg)"), row, 0)
        self.phi_start_spin = QDoubleSpinBox()
        self.phi_start_spin.setRange(0.0, 360.0)
        self.phi_start_spin.setDecimals(2)
        self.phi_start_spin.setSingleStep(1.0)
        grid_layout.addWidget(self.phi_start_spin, row, 1, 1, 2)
        row += 1

        grid_layout.addWidget(QLabel("Phi Stop (deg)"), row, 0)
        self.phi_stop_spin = QDoubleSpinBox()
        self.phi_stop_spin.setRange(0.0, 360.0)
        self.phi_stop_spin.setDecimals(2)
        self.phi_stop_spin.setSingleStep(1.0)
        grid_layout.addWidget(self.phi_stop_spin, row, 1, 1, 2)
        row += 1

        grid_layout.addWidget(QLabel("Phi Steps"), row, 0)
        self.phi_steps_spin = QSpinBox()
        self.phi_steps_spin.setMinimum(1)
        self.phi_steps_spin.setMaximum(1000)
        self.phi_steps_spin.setValue(1)
        grid_layout.addWidget(self.phi_steps_spin, row, 1, 1, 2)
        row += 1

        grid_layout.addWidget(QLabel("Theta (Elevation, deg)"), row, 0)
        self.theta_spin = QDoubleSpinBox()
        self.theta_spin.setRange(-90.0, 90.0)
        self.theta_spin.setDecimals(2)
        self.theta_spin.setSingleStep(1.0)
        grid_layout.addWidget(self.theta_spin, row, 1, 1, 2)
        row += 1

        # ---------- Frequency Sweep ----------
        grid_layout.addWidget(QLabel("Frequency Start (Hz)"), row, 0)
        self.freq_start_spin = QDoubleSpinBox()
        self.freq_start_spin.setMinimum(0.0)
        self.freq_start_spin.setDecimals(3)
        grid_layout.addWidget(self.freq_start_spin, row, 1, 1, 2)
        row += 1

        grid_layout.addWidget(QLabel("Frequency Stop (Hz)"), row, 0)
        self.freq_stop_spin = QDoubleSpinBox()
        self.freq_stop_spin.setMinimum(0.0)
        self.freq_stop_spin.setDecimals(3)
        grid_layout.addWidget(self.freq_stop_spin, row, 1, 1, 2)
        row += 1

        grid_layout.addWidget(QLabel("Frequency Steps"), row, 0)
        self.freq_steps_spin = QSpinBox()
        self.freq_steps_spin.setMinimum(1)
        grid_layout.addWidget(self.freq_steps_spin, row, 1, 1, 2)
        row += 1

        # ---------- Ground Plane ----------
        grid_layout.addWidget(QLabel("Ground Plane"), row, 0)
        self.ground_plane_checkbox = QCheckBox("")
        grid_layout.addWidget(self.ground_plane_checkbox, row, 1, 1, 2)
        row += 1

        # ---------- Compute ----------
        grid_layout.addWidget(QLabel("Use GPU"), row, 0)
        self.use_gpu_checkbox = QCheckBox("")
        grid_layout.addWidget(self.use_gpu_checkbox, row, 1, 1, 2)
        row += 1

        # ---------- Ray Tracing ----------
        grid_layout.addWidget(QLabel("Rays / Wavelength"), row, 0)
        self.rays_per_wavelength_spin = QSpinBox()
        self.rays_per_wavelength_spin.setMinimum(1)
        grid_layout.addWidget(self.rays_per_wavelength_spin, row, 1, 1, 2)
        row += 1

        grid_layout.addWidget(QLabel("Max Bounces"), row, 0)
        self.max_bounces_spin = QSpinBox()
        self.max_bounces_spin.setMinimum(1)
        grid_layout.addWidget(self.max_bounces_spin, row, 1, 1, 2)
        row += 1

        # ---------- Simulate ----------
        self.simulate_button = QPushButton("Simulate")
        self.simulate_button.setStyleSheet("font-weight: bold; padding: 10px;")
        # self.simulate_button.clicked.connect() # TODO: Connect
        grid_layout.addWidget(self.simulate_button, row, 0, 1, 3)
        row += 1

        grid_layout.setRowStretch(row - 2, 1)

        layout.addLayout(grid_layout)
        layout.addStretch()

    def get_data(self) -> dict:
        return {
            "polarization": self.polarization_combo.current_data(),
            "angles": {
                "phi_start_deg": self.phi_start_spin.value(),
                "phi_stop_deg": self.phi_stop_spin.value(),
                "phi_steps": self.phi_steps_spin.value(),
                "theta_deg": self.theta_spin.value(),
            },
            "ray_tracing": {
                "rays_per_wavelength": self.rays_per_wavelength_spin.value(),
                "max_bounces": self.max_bounces_spin.value(),
            },
            "ground_plane": {
                "use_ground_plane": self.ground_plane_checkbox.isChecked(),
            },
            "compute": {"use_gpu": self.use_gpu_checkbox.isChecked()},
            "frequency_sweep": {
                "start_hz": self.freq_start_spin.value(),
                "stop_hz": self.freq_stop_spin.value(),
                "steps": self.freq_steps_spin.value(),
            },
        }
