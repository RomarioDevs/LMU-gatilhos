from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class TelemetrySnapshot:
    connected: bool = False
    game_active: bool = False

    # Entradas reportadas pelo LMU (fallback quando o Fanatec não está mapeado).
    throttle: float = 0.0
    brake: float = 0.0
    clutch: float = 0.0
    steering: float = 0.0

    # Dinâmica do carro. O leitor LMU preencherá estes campos quando validado.
    rpm: float = 0.0
    rpm_max: float = 0.0
    speed_kph: float = 0.0
    grip_slip: float = 0.0
    abs_active: bool = False
    tc_active: bool = False
    ffb_torque: float = 0.0
    steering_torque: float = 0.0
    lateral_accel: float = 0.0
    longitudinal_accel: float = 0.0
    suspension_roughness: float = 0.0
    curb_intensity: float = 0.0
    impact_magnitude: float = 0.0
    impact_time: float = 0.0
    sample_time: float = 0.0

    # Entradas reais lidas do Fanatec CSL DD via joystick/DirectInput.
    fanatec_connected: bool = False
    fanatec_name: str = ""
    fanatec_throttle: float | None = None
    fanatec_brake: float | None = None
    fanatec_steering: float | None = None
    fanatec_raw_axes: tuple[float, ...] = ()

    track: str = ""
    vehicle: str = ""
    error: str = ""


@dataclass(frozen=True, slots=True)
class FeedbackCommand:
    r2_strength: float = 0.0
    l2_strength: float = 0.0
    low_frequency: float = 0.0
    high_frequency: float = 0.0

    @property
    def rumble(self) -> float:
        """Compatibilidade com a versão inicial do motor de feedback."""
        return max(self.low_frequency, self.high_frequency)
