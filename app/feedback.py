from dataclasses import dataclass
import time

from app.models import FeedbackCommand, TelemetrySnapshot


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, float(value)))


def pulse(time_s: float, frequency_hz: float, duty: float = 0.42) -> float:
    phase = (time_s * frequency_hz) % 1.0
    return 1.0 if phase < duty else 0.12


@dataclass
class FeedbackSettings:
    r2_max: float = 0.68
    l2_max: float = 0.72
    rumble_max: float = 0.42
    slip_threshold: float = 0.20
    smoothing: float = 0.34
    enabled: bool = False


class FeedbackEngine:
    """Transforma pedais e telemetria em resistência adaptativa e hápticos."""

    def __init__(self, settings: FeedbackSettings | None = None):
        self.settings = settings or FeedbackSettings()
        self._r2 = 0.0
        self._l2 = 0.0
        self._low = 0.0
        self._high = 0.0
        self._impact_started = -1.0
        self._last_impact_time = -1.0

    def reset(self) -> FeedbackCommand:
        self._r2 = self._l2 = self._low = self._high = 0.0
        self._impact_started = -1.0
        return FeedbackCommand()

    def update(self, data: TelemetrySnapshot) -> FeedbackCommand:
        has_fanatec_pedals = (
            data.fanatec_connected
            and (data.fanatec_throttle is not None or data.fanatec_brake is not None)
        )
        source_active = data.game_active or has_fanatec_pedals

        if not self.settings.enabled or not source_active:
            return self.reset()

        # Fanatec é a referência dos pedais quando os eixos foram mapeados.
        # O valor do LMU permanece como fallback.
        throttle = clamp(
            data.fanatec_throttle
            if data.fanatec_throttle is not None
            else data.throttle
        )
        brake = clamp(
            data.fanatec_brake
            if data.fanatec_brake is not None
            else data.brake
        )

        alpha = clamp(self.settings.smoothing, 0.02, 1.0)
        now = data.sample_time if data.sample_time > 0 else time.monotonic()

        rpm_ratio = (
            clamp(data.rpm / data.rpm_max)
            if data.rpm_max > 0 and data.rpm > 0
            else 0.0
        )

        # Perfil progressivo: pouca resistência no início do curso e aumento
        # acentuado perto do fim, acompanhando a pressão/posição do pedal.
        r2_curve = throttle ** 1.28
        l2_curve = brake ** 1.36
        r2_load = 0.82 + 0.18 * rpm_ratio if rpm_ratio > 0 else 1.0
        target_r2 = (
            self.settings.r2_max * r2_curve * r2_load
            if throttle > 0.015 else 0.0
        )
        target_l2 = (
            self.settings.l2_max * l2_curve
            if brake > 0.015 else 0.0
        )

        # O estado ABS/TC só é real quando o leitor LMU preencher esses campos.
        slip = clamp(
            (data.grip_slip - self.settings.slip_threshold)
            / max(0.01, 1.0 - self.settings.slip_threshold)
        )
        slip_haptic = slip * (0.20 + 0.80 * pulse(now, 8.0, 0.46))
        abs_haptic = (
            0.86 * (0.16 + 0.84 * pulse(now, 16.0, 0.32))
            if data.abs_active else 0.0
        )
        tc_haptic = (
            0.72 * (0.16 + 0.84 * pulse(now, 11.0, 0.40))
            if data.tc_active else 0.0
        )
        curb_haptic = clamp(data.curb_intensity) * (
            0.16 + 0.84 * pulse(now, 22.0, 0.36)
        )

        # Vibração grave para suspensão/impacto; aguda para pneu, ABS, TC e zebra.
        low_target = clamp(data.suspension_roughness)
        if data.impact_time > self._last_impact_time + 0.001:
            self._last_impact_time = data.impact_time
            self._impact_started = now
        impact_age = now - self._impact_started
        impact_envelope = (
            clamp(1.0 - impact_age / 0.22)
            if 0.0 <= impact_age < 0.22 else 0.0
        )
        if data.impact_magnitude > 0:
            impact_strength = clamp(
                data.impact_magnitude / (data.impact_magnitude + 1.0)
            )
            low_target = max(low_target, impact_envelope * impact_strength)

        high_target = max(slip_haptic, abs_haptic, tc_haptic, curb_haptic)
        low_target = clamp(low_target * self.settings.rumble_max)
        high_target = clamp(high_target * self.settings.rumble_max)

        self._r2 += (target_r2 - self._r2) * alpha
        self._l2 += (target_l2 - self._l2) * alpha
        self._low += (low_target - self._low) * alpha
        self._high += (high_target - self._high) * alpha

        return FeedbackCommand(
            r2_strength=clamp(self._r2),
            l2_strength=clamp(self._l2),
            low_frequency=clamp(self._low),
            high_frequency=clamp(self._high),
        )
