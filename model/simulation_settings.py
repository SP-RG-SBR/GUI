from dataclasses import dataclass
from enum import Enum


class Polarization(Enum):
    HH = 1
    VV = 2
    HV = 3
    VH = 4


@dataclass
class SimulationSettings:
    polarizations: list[Polarization]
    phi_start: float
    phi_stop: float
    phi_steps: int
    theta: float
    freq_start: float
    freq_stop: float
    freq_steps: int
    ground_plane: bool
    use_gpu: bool
    rays_per_wavelength: int
    max_bounces: int
