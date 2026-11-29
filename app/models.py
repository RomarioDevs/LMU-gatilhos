from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class TelemetrySnapshot:
    connected: bool = False
    game_active: bool = False
    throttle: float = 0.0
    brake: float = 0.0
    rpm: float = 0.0
    speed_kph: float = 0.0
    grip_slip: float = 0.0
    track: str = ''
    vehicle: str = ''
    error: str = ''

@dataclass(frozen=True, slots=True)
class FeedbackCommand:
    r2_strength: float = 0.0
    l2_strength: float = 0.0
    rumble: float = 0.0
