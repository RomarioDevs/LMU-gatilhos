"""LMU shared-memory adapter boundary.

The binary SharedMemoryInterface layout changes with game releases. This module
fails closed until a matching, version-checked reader is installed/configured;
it never guesses offsets or interprets arbitrary bytes as telemetry.
"""
import time
from app.models import TelemetrySnapshot

class TelemetryReader:
    def __init__(self):
        self._last_error = 'Leitor LMU ainda precisa ser validado com o header SharedMemoryInterface da instalação.'
        self._last_seen = 0.0

    def read(self) -> TelemetrySnapshot:
        # Safe placeholder: do not fabricate data or send effects when no validated
        # memory-map structure is available. Replace with a ctypes mapping built
        # against the installed LMU Support/SharedMemoryInterface header.
        return TelemetrySnapshot(error=self._last_error)

    def close(self) -> None:
        pass
