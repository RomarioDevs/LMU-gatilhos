import tkinter as tk
from tkinter import ttk, messagebox
from dataclasses import replace

from app.telemetry import TelemetryReader
from app.fanatec import FanatecInput
from app.controller import DualSenseController
from app.feedback import FeedbackEngine, FeedbackSettings


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("LMU DualSense Feedback")
        self.root.geometry("900x790")
        self.root.minsize(780, 680)

        self.reader = TelemetryReader()
        self.fanatec = FanatecInput()
        self.controller = DualSenseController()
        self.settings = FeedbackSettings()
        self.engine = FeedbackEngine(self.settings)
        self._feedback_active = False
        self._axis_count = -1
        self._input_ready = False

        self._build()
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.after(20, self.refresh)

    def _build(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        outer = ttk.Frame(self.root, padding=18)
        outer.pack(fill="both", expand=True)

        ttk.Label(
            outer, text="LMU DUALSENSE FEEDBACK",
            font=("Segoe UI", 19, "bold")
        ).pack(anchor="w")
        ttk.Label(
            outer,
            text="Fanatec CSL DD • Resistência progressiva em R2/L2 • Vibração por telemetria",
            foreground="#777"
        ).pack(anchor="w", pady=(2, 12))

        status = ttk.LabelFrame(outer, text="Conexões", padding=10)
        status.pack(fill="x")
        self.lmu_label = ttk.Label(status, text="LMU: leitor de telemetria não validado")
        self.lmu_label.pack(anchor="w")
        self.fanatec_label = ttk.Label(status, text="Fanatec: procurando base CSL DD...")
        self.fanatec_label.pack(anchor="w", pady=(4, 0))
        self.pad_label = ttk.Label(status, text="DualSense: desconectado")
        self.pad_label.pack(anchor="w", pady=(4, 0))

        wheel = ttk.LabelFrame(outer, text="Fanatec CSL DD • mapeamento de eixos", padding=10)
        wheel.pack(fill="x", pady=10)
        ttk.Label(
            wheel,
            text="Pise nos pedais e observe os valores brutos. Selecione o eixo que varia para cada pedal.",
            wraplength=820
        ).pack(anchor="w")

        self.axis_vars = {}
        self.invert_vars = {}
        self.axis_boxes = {}
        for control, label in (
            ("throttle", "Acelerador → R2"),
            ("brake", "Freio → L2"),
            ("steering", "Volante (leitura)"),
        ):
            row = ttk.Frame(wheel)
            row.pack(fill="x", pady=3)
            ttk.Label(row, text=label, width=25).pack(side="left")
            variable = tk.StringVar(value="LMU")
            self.axis_vars[control] = variable
            combo = ttk.Combobox(
                row, textvariable=variable, values=["LMU"],
                state="readonly", width=14
            )
            combo.pack(side="left", padx=(4, 12))
            combo.bind(
                "<<ComboboxSelected>>",
                lambda _event, key=control: self._axis_changed(key)
            )
            self.axis_boxes[control] = combo

            invert = tk.BooleanVar(value=self.fanatec.invert[control])
            self.invert_vars[control] = invert
            ttk.Checkbutton(
                row, text="Inverter",
                variable=invert,
                command=lambda key=control: self._invert_changed(key)
            ).pack(side="left")

        self.axis_values = ttk.Label(
            wheel, text="Eixos: aguardando Fanatec...",
            font=("Consolas", 9)
        )
        self.axis_values.pack(anchor="w", pady=(7, 0))
        ttk.Label(
            wheel,
            text="O mapeamento é salvo automaticamente. Pedais conectados à base pelo RJ12 são lidos pelo USB da base.",
            wraplength=820, foreground="#777"
        ).pack(anchor="w", pady=(5, 0))

        controls = ttk.LabelFrame(outer, text="Resistência dos gatilhos e vibração", padding=10)
        controls.pack(fill="x", pady=8)
        self.vars = {}
        for key, label, initial in (
            ("r2_max", "R2 • força máxima do acelerador", 68),
            ("l2_max", "L2 • força máxima do freio", 72),
            ("rumble_max", "Vibração dos motores", 42),
        ):
            row = ttk.Frame(controls)
            row.pack(fill="x", pady=3)
            ttk.Label(row, text=label, width=34).pack(side="left")
            var = tk.IntVar(value=initial)
            self.vars[key] = var
            ttk.Scale(
                row, from_=0, to=100, variable=var, orient="horizontal"
            ).pack(side="left", fill="x", expand=True, padx=8)
            ttk.Label(row, textvariable=var, width=4).pack(side="right")

        curve_row = ttk.Frame(controls)
        curve_row.pack(fill="x", pady=(7, 2))
        ttk.Label(curve_row, text="Progressividade da resistência", width=34).pack(side="left")
        self.curve_var = tk.DoubleVar(value=1.85)
        ttk.Scale(
            curve_row, from_=1.0, to=3.0, variable=self.curve_var,
            orient="horizontal"
        ).pack(side="left", fill="x", expand=True, padx=8)
        self.curve_label = ttk.Label(curve_row, text="1.9", width=4)
        self.curve_label.pack(side="right")

        ttk.Label(
            controls,
            text="Pedal solto = sem resistência • meio curso = força intermediária • pedal no fim = força máxima.",
            wraplength=820, foreground="#777"
        ).pack(anchor="w", pady=(5, 0))

        self.enabled = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            outer,
            text="Ativar resistência progressiva e feedback do DualSense",
            variable=self.enabled,
            command=self.toggle
        ).pack(anchor="w", pady=(3, 8))

        actions = ttk.Frame(outer)
        actions.pack(fill="x")
        ttk.Button(
            actions, text="Conectar DualSense", command=self.detect
        ).pack(side="left")
        ttk.Button(
            actions, text="Parar / neutralizar", command=self.stop
        ).pack(side="left", padx=8)

        telemetry = ttk.LabelFrame(outer, text="Leitura em tempo real", padding=10)
        telemetry.pack(fill="both", expand=True, pady=10)
        self.values = ttk.Label(
            telemetry,
            text="Acelerador: —    Freio: —    RPM: —    Velocidade: —",
            font=("Consolas", 10)
        )
        self.values.pack(anchor="w")
        self.events = ttk.Label(
            telemetry,
            text="Grip: —    ABS: —    TC: —    Zebra: —",
            font=("Consolas", 10)
        )
        self.events.pack(anchor="w", pady=(5, 0))
        self.feedback_label = ttk.Label(
            telemetry, text="Feedback: desativado", foreground="#777"
        )
        self.feedback_label.pack(anchor="w", pady=(8, 0))

        note = (
            "O leitor real de ABS, TC, suspensão, zebra e impactos do LMU ainda precisa "
            "ser validado para a versão instalada. Até lá, a resistência progressiva usa "
            "os pedais Fanatec mapeados (ou as entradas de pedal do LMU)."
        )
        ttk.Label(
            outer, text=note, wraplength=850, foreground="#8a641f"
        ).pack(anchor="w", pady=(4, 0))

    def _axis_changed(self, control):
        selected = self.axis_vars[control].get()
        axis = None
        if selected.startswith("Eixo "):
            try:
                axis = int(selected.split(" ", 1)[1])
            except ValueError:
                axis = None
        self.fanatec.set_axis(control, axis)

    def _invert_changed(self, control):
        self.fanatec.set_invert(control, self.invert_vars[control].get())

    def _update_axis_options(self, wheel):
        count = len(wheel.axes)
        if count == self._axis_count:
            return
        self._axis_count = count
        options = ["LMU"] + [f"Eixo {index}" for index in range(count)]
        for control, combo in self.axis_boxes.items():
            combo["values"] = options
            mapped = self.fanatec.axis_map[control]
            if mapped is not None and mapped < count:
                self.axis_vars[control].set(f"Eixo {mapped}")
            else:
                self.axis_vars[control].set("LMU")

    def toggle(self):
        if self.enabled.get() and not self.controller.connected:
            self.enabled.set(False)
            messagebox.showinfo(
                "Conecte o controle",
                "Conecte o DualSense antes de ativar os efeitos."
            )
            return
        if self.enabled.get() and not self._input_ready:
            self.enabled.set(False)
            messagebox.showinfo(
                "Entrada não configurada",
                "Conecte o Fanatec e selecione os eixos de acelerador e freio, ou entre na pista com telemetria LMU válida."
            )
            return
        if not self.enabled.get():
            self.settings.enabled = False
            self.engine.reset()
            if self.controller.connected:
                self.controller.neutral()
            self._feedback_active = False

    def detect(self):
        if self.controller.connect():
            self.pad_label.config(
                text=f"DualSense: conectado via {self.controller.connection_type}"
            )
        else:
            self.pad_label.config(text="DualSense: " + self.controller.error)

    def stop(self):
        self.enabled.set(False)
        self.settings.enabled = False
        self.engine.reset()
        self._feedback_active = False
        self.controller.stop()
        self.pad_label.config(text="DualSense: efeitos parados")
        self.feedback_label.config(text="Feedback: desativado")

    def refresh(self):
        data = self.reader.read()
        wheel = self.fanatec.poll()
        self._update_axis_options(wheel)
        data = replace(
            data,
            fanatec_connected=wheel.connected,
            fanatec_name=wheel.name,
            fanatec_throttle=wheel.throttle,
            fanatec_brake=wheel.brake,
            fanatec_steering=wheel.steering,
            fanatec_raw_axes=wheel.axes,
        )

        if data.connected:
            self.lmu_label.config(
                text="LMU: conectado • " + (
                    "em pista" if data.game_active else (data.error or "aguardando pista")
                )
            )
        else:
            self.lmu_label.config(
                text="LMU: " + (data.error or "telemetria ainda não disponível")
            )

        if wheel.connected:
            self.fanatec_label.config(text=f"Fanatec: {wheel.name} conectado • {len(wheel.axes)} eixos")
        else:
            self.fanatec_label.config(text="Fanatec: " + (wheel.error or "não conectado"))

        self.axis_values.config(
            text="Eixos brutos: " + (
                " | ".join(f"{i}: {value:+.2f}" for i, value in enumerate(wheel.axes))
                if wheel.axes else "sem leitura"
            )
        )

        throttle_view = (
            data.fanatec_throttle
            if data.fanatec_throttle is not None else data.throttle
        )
        brake_view = (
            data.fanatec_brake
            if data.fanatec_brake is not None else data.brake
        )
        self.values.config(
            text=(
                f"R2/acelerador: {throttle_view:5.0%}    "
                f"L2/freio: {brake_view:5.0%}    "
                f"RPM: {data.rpm:5.0f}    Velocidade: {data.speed_kph:6.1f} km/h"
            )
        )
        self.events.config(
            text=(
                f"Grip/slip: {data.grip_slip:4.0%}    "
                f"ABS: {'ATIVO' if data.abs_active else '—'}    "
                f"TC: {'ATIVO' if data.tc_active else '—'}"
            )
        )

        self.settings.r2_max = self.vars["r2_max"].get() / 100
        self.settings.l2_max = self.vars["l2_max"].get() / 100
        self.settings.rumble_max = self.vars["rumble_max"].get() / 100
        self.settings.curve_power = self.curve_var.get()
        self.curve_label.config(text=f"{self.settings.curve_power:.1f}")
        self.settings.enabled = bool(self.enabled.get())

        fanatec_pedals_ready = (
            wheel.connected
            and wheel.throttle is not None
            and wheel.brake is not None
        )
        self._input_ready = data.game_active or fanatec_pedals_ready
        can_apply = (
            self.enabled.get()
            and self.controller.connected
            and self._input_ready
        )

        if can_apply:
            command = self.engine.update(data)
            self.controller.apply(command)
            self._feedback_active = True
            if self.controller.error:
                self.feedback_label.config(text=self.controller.error)
            else:
                self.feedback_label.config(
                    text=(
                        f"Ativo • R2 {command.r2_strength:.0%} • "
                        f"L2 {command.l2_strength:.0%} • "
                        f"vibração grave {command.low_frequency:.0%} • "
                        f"aguda {command.high_frequency:.0%}"
                    )
                )
        else:
            self.settings.enabled = False
            self.engine.reset()
            if self._feedback_active and self.controller.connected:
                self.controller.neutral()
            self._feedback_active = False
            if self.enabled.get():
                self.feedback_label.config(text="Feedback aguardando uma fonte de entrada válida.")
            else:
                self.feedback_label.config(text="Feedback: desativado")

        if self.controller.connected:
            self.pad_label.config(
                text=f"DualSense: conectado via {self.controller.connection_type}"
            )
        self.root.after(20, self.refresh)

    def close(self):
        self.stop()
        self.reader.close()
        self.fanatec.close()
        self.root.destroy()


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()
