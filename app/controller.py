"""DualSense HID adapter using pydualsense (USB and Bluetooth auto-detection)."""

class DualSenseController:
    def __init__(self):
        self.device = None
        self.connected = False
        self.connection_type = 'desconectado'
        self.error = ''
        self._trigger_mode = None

    def connect(self) -> bool:
        self.stop()
        try:
            from pydualsense import pydualsense
            from pydualsense.enums import ConnectionType
            self.device = pydualsense()
            self.device.init()
            self.connected = True
            self.connection_type = 'USB' if self.device.conType == ConnectionType.USB else 'Bluetooth'
            self.error = ''
            self._trigger_mode = None
            self.neutral()
            return True
        except Exception as exc:
            self.error = f'Falha ao conectar DualSense: {exc}'
            self.device = None
            self.connected = False
            return False

    def apply(self, command) -> None:
        if not self.connected or self.device is None:
            return
        try:
            from pydualsense.enums import TriggerModes
            # Rigid mode provides a continuous adaptive resistance profile.
            for trigger, strength in ((self.device.triggerR, command.r2_strength),
                                      (self.device.triggerL, command.l2_strength)):
                value = max(0, min(255, round(float(strength) * 255)))
                mode = TriggerModes.Rigid if value > 0 else TriggerModes.Off
                trigger.setMode(mode)
                if value > 0:
                    trigger.setForce(1, value)
            rumble = max(0, min(255, round(float(command.rumble) * 255)))
            self.device.setLeftMotor(rumble)
            self.device.setRightMotor(rumble)
        except Exception as exc:
            self.error = f'Erro ao enviar feedback: {exc}'
            self.neutral()

    def neutral(self) -> None:
        if not self.connected or self.device is None:
            return
        try:
            from pydualsense.enums import TriggerModes
            self.device.triggerL.setMode(TriggerModes.Off)
            self.device.triggerR.setMode(TriggerModes.Off)
            self.device.setLeftMotor(0)
            self.device.setRightMotor(0)
        except Exception as exc:
            self.error = f'Erro ao neutralizar controle: {exc}'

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
        self.connection_type = 'desconectado'
