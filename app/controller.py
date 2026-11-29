"""Adaptador HID do DualSense via pydualsense (USB/Bluetooth)."""


class DualSenseController:
    def __init__(self):
        self.device = None
        self.connected = False
        self.connection_type = "desconectado"
        self.error = ""
        self._r2_force = None
        self._l2_force = None
        self._r2_mode = None
        self._l2_mode = None

    def connect(self) -> bool:
        self.stop()
        try:
            from pydualsense import pydualsense
            from pydualsense.enums import ConnectionType

            self.device = pydualsense()
            self.device.init()
            self.connected = True
            self.connection_type = (
                "USB" if self.device.conType == ConnectionType.USB else "Bluetooth"
            )
            self.error = ""
            self.neutral()
            return True
        except Exception as exc:
            self.error = f"Falha ao conectar DualSense: {exc}"
            self.device = None
            self.connected = False
            return False

    def _apply_trigger(self, trigger, strength: float, side: str) -> None:
        from pydualsense.enums import TriggerModes

        value = max(0, min(255, round(float(strength) * 255)))
        mode = TriggerModes.Rigid if value > 0 else TriggerModes.Off
        mode_attr = f"_{side}_mode"
        force_attr = f"_{side}_force"

        if getattr(self, mode_attr) != mode:
            trigger.setMode(mode)
            setattr(self, mode_attr, mode)
            if value == 0:
                setattr(self, force_attr, 0)

        if value > 0:
            previous = getattr(self, force_attr)
            # 1 ponto de diferença = ajuste fino da força progressiva.
            if previous is None or abs(value - previous) >= 1:
                trigger.setForce(1, value)
                setattr(self, force_attr, value)

    def apply(self, command) -> None:
        if not self.connected or self.device is None:
            return
        try:
            # Os valores já chegam progressivos do motor de feedback.
            self._apply_trigger(self.device.triggerR, command.r2_strength, "r2")
            self._apply_trigger(self.device.triggerL, command.l2_strength, "l2")

            low = max(0, min(255, round(float(command.low_frequency) * 255)))
            high = max(0, min(255, round(float(command.high_frequency) * 255)))
            self.device.setLeftMotor(low)
            self.device.setRightMotor(high)
            self.error = ""
        except Exception as exc:
            self.error = f"Erro ao enviar feedback: {exc}"
            self.neutral()

    def neutral(self) -> None:
        if not self.connected or self.device is None:
            return
        try:
            from pydualsense.enums import TriggerModes

            self.device.triggerL.setMode(TriggerModes.Off)
            self.device.triggerR.setMode(TriggerModes.Off)
            self.device.triggerL.setForce(1, 0)
            self.device.triggerR.setForce(1, 0)
            self.device.setLeftMotor(0)
            self.device.setRightMotor(0)
            self._r2_force = self._l2_force = 0
            self._r2_mode = self._l2_mode = TriggerModes.Off
        except Exception as exc:
            self.error = f"Erro ao neutralizar controle: {exc}"

    def stop(self) -> None:
        if self.device is not None:
            try:
                if self.connected:
                    self.neutral()
                    self.device.close()
            except Exception:
                pass
        self.device = None
        self.connected = False
        self.connection_type = "desconectado"
        self._r2_force = self._l2_force = None
        self._r2_mode = self._l2_mode = None
