"""Leitura somente-leitura dos eixos do Fanatec CSL DD pelo SDL/DirectInput.

O driver Fanatec continua responsável pelo force feedback da base. Este módulo
apenas observa os eixos e botões expostos ao Windows.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import time


@dataclass(frozen=True, slots=True)
class FanatecSnapshot:
    connected: bool = False
    name: str = ""
    axes: tuple[float, ...] = ()
    throttle: float | None = None
    brake: float | None = None
    steering: float | None = None
    buttons: tuple[int, ...] = ()
    error: str = ""


class FanatecInput:
    """Localiza a base Fanatec e lê eixos sem enviar comandos ao volante."""

    def __init__(self) -> None:
        self._pygame = None
        self._joystick = None
        self._device_index = None
        self._last_error = ""
        self._next_scan = 0.0
        self.axis_map: dict[str, int | None] = {
            "throttle": None,
            "brake": None,
            "steering": None,
        }
        self.invert: dict[str, bool] = {
            "throttle": False,
            "brake": False,
            "steering": False,
        }
        self.config_path = (
            Path(os.environ.get("APPDATA", str(Path.home())))
            / "LMU-DualSense-Feedback"
            / "fanatec.json"
        )
        self._load_config()

    def _load_config(self) -> None:
        try:
            if not self.config_path.exists():
                return
            data = json.loads(self.config_path.read_text(encoding="utf-8"))
            for key in self.axis_map:
                value = data.get("axis_map", {}).get(key)
                self.axis_map[key] = int(value) if value is not None else None
                self.invert[key] = bool(data.get("invert", {}).get(key, False))
        except (OSError, ValueError, TypeError):
            self._last_error = "Não foi possível carregar o mapeamento salvo do Fanatec."

    def save_config(self) -> None:
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"axis_map": self.axis_map, "invert": self.invert}
        self.config_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def set_axis(self, control: str, axis: int | None) -> None:
        if control not in self.axis_map:
            raise ValueError(f"Controle Fanatec desconhecido: {control}")
        self.axis_map[control] = axis
        self.save_config()

    def set_invert(self, control: str, invert: bool) -> None:
        if control not in self.invert:
            raise ValueError(f"Controle Fanatec desconhecido: {control}")
        self.invert[control] = bool(invert)
        self.save_config()

    @staticmethod
    def _normalize_pedal(raw: float, invert: bool) -> float:
        # Os eixos de joystick do SDL são normalizados para -1..+1.
        value = max(0.0, min(1.0, (float(raw) + 1.0) / 2.0))
        return 1.0 - value if invert else value

    @staticmethod
    def _normalize_steering(raw: float, invert: bool) -> float:
        value = max(-1.0, min(1.0, float(raw)))
        return -value if invert else value

    def _init_sdl(self) -> None:
        if self._pygame is not None:
            return
        import pygame

        pygame.init()
        pygame.joystick.init()
        self._pygame = pygame

    def _find_device(self) -> bool:
        self._init_sdl()
        pygame = self._pygame
        self._next_scan = time.monotonic() + 1.0
        pygame.joystick.quit()
        pygame.joystick.init()

        for index in range(pygame.joystick.get_count()):
            candidate = pygame.joystick.Joystick(index)
            candidate.init()
            name = candidate.get_name() or ""
            normalized = name.casefold()
            if "fanatec" in normalized or "0eb7" in normalized:
                self._joystick = candidate
                self._device_index = index
                self._last_error = ""
                return True
            candidate.quit()

        self._joystick = None
        self._device_index = None
        self._last_error = (
            "Fanatec não encontrado. Verifique USB, driver e modo PC (LED vermelho)."
        )
        return False

    def poll(self) -> FanatecSnapshot:
        try:
            self._init_sdl()
            self._pygame.event.pump()

            if self._joystick is None or not self._joystick.get_init():
                if time.monotonic() < self._next_scan or not self._find_device():
                    return FanatecSnapshot(error=self._last_error)

            joystick = self._joystick
            if joystick is None:
                return FanatecSnapshot(error="Fanatec não conectado.")

            self._pygame.event.pump()
            axes = tuple(
                float(joystick.get_axis(i))
                for i in range(joystick.get_numaxes())
            )
            buttons = tuple(
                int(joystick.get_button(i))
                for i in range(joystick.get_numbuttons())
            )

            def read_control(control: str) -> float | None:
                axis = self.axis_map[control]
                if axis is None or axis < 0 or axis >= len(axes):
                    return None
                if control == "steering":
                    return self._normalize_steering(
                        axes[axis], self.invert[control]
                    )
                return self._normalize_pedal(axes[axis], self.invert[control])

            return FanatecSnapshot(
                connected=True,
                name=joystick.get_name(),
                axes=axes,
                throttle=read_control("throttle"),
                brake=read_control("brake"),
                steering=read_control("steering"),
                buttons=buttons,
            )
        except Exception as exc:
            self._joystick = None
            self._device_index = None
            self._next_scan = 0.0
            self._last_error = f"Falha ao ler Fanatec: {exc}"
            return FanatecSnapshot(error=self._last_error)

    def close(self) -> None:
        try:
            if self._joystick is not None:
                self._joystick.quit()
        except Exception:
            pass
        try:
            if self._pygame is not None:
                self._pygame.joystick.quit()
                self._pygame.quit()
        except Exception:
            pass
        self._joystick = None
        self._device_index = None
        self._pygame = None
