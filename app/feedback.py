from dataclasses import dataclass
from app.models import FeedbackCommand, TelemetrySnapshot

def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, float(value)))

@dataclass
class FeedbackSettings:
    r2_max: float = 0.42
    l2_max: float = 0.42
    rumble_max: float = 0.18
    slip_threshold: float = 0.22
    smoothing: float = 0.22
    enabled: bool = False

class FeedbackEngine:
    """Pure mapping layer; no HID calls are made here."""
    def __init__(self, settings: FeedbackSettings | None = None):
        self.settings = settings or FeedbackSettings()
        self._r2 = self._l2 = self._rumble = 0.0

    def reset(self) -> FeedbackCommand:
        self._r2 = self._l2 = self._rumble = 0.0
        return FeedbackCommand()

    def update(self, data: TelemetrySnapshot) -> FeedbackCommand:
        if not self.settings.enabled or not data.connected or not data.game_active:
            return self.reset()
        a = clamp(self.settings.smoothing)
        target_r2 = clamp(data.throttle) * clamp(self.settings.r2_max)
        target_l2 = clamp(data.brake) * clamp(self.settings.l2_max)
        slip = clamp((data.grip_slip - self.settings.slip_threshold) / max(0.01, 1 - self.settings.slip_threshold))
        target_rumble = slip * clamp(self.settings.rumble_max)
        self._r2 += (target_r2 - self._r2) * a
        self._l2 += (target_l2 - self._l2) * a
        self._rumble += (target_rumble - self._rumble) * a
        return FeedbackCommand(self._r2, self._l2, self._rumble)
