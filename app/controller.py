"""DualSense adapter.

The pydualsense project is used as the initial HID dependency. Its API and
adaptive-trigger support must be confirmed on the target Windows machine before
enabling output. This adapter intentionally fails closed rather than guessing
method names or sending malformed HID reports.
"""
class DualSenseController:
    def __init__(self):
        self.device = None
        self.connected = False
        self.error = 'Backend HID ainda não validado. Conecte por USB e execute o diagnóstico.'

    def connect(self) -> bool:
        try:
            import pydualsense  # noqa: F401
            self.error = ('Biblioteca pydualsense encontrada, mas a API de gatilhos precisa ser '
                          'validada com a versão instalada antes de enviar efeitos.')
        except ImportError:
            self.error = 'pydualsense não instalado. Execute install.bat.'
        return False

    def apply(self, command) -> None:
        # No output until adaptive-trigger packet semantics are verified.
        return None

    def stop(self) -> None:
        if self.device is not None:
            try:
                self.device.close()
            except Exception:
                pass
        self.device = None
        self.connected = False
