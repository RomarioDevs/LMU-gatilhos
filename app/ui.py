import tkinter as tk
from tkinter import ttk, messagebox
from app.telemetry import TelemetryReader
from app.controller import DualSenseController
from app.feedback import FeedbackEngine, FeedbackSettings

class App:
    def __init__(self, root):
        self.root = root
        self.root.title('LMU DualSense Feedback')
        self.root.geometry('760x560')
        self.root.minsize(680, 500)
        self.reader = TelemetryReader()
        self.controller = DualSenseController()
        self.settings = FeedbackSettings()
        self.engine = FeedbackEngine(self.settings)
        self._build()
        self.root.protocol('WM_DELETE_WINDOW', self.close)
        self.root.after(250, self.refresh)

    def _build(self):
        style = ttk.Style()
        try: style.theme_use('clam')
        except tk.TclError: pass
        outer = ttk.Frame(self.root, padding=22)
        outer.pack(fill='both', expand=True)
        ttk.Label(outer, text='LMU DUALSENSE FEEDBACK', font=('Segoe UI', 19, 'bold')).pack(anchor='w')
        ttk.Label(outer, text='Telemetria de corrida • Gatilhos adaptativos • Hápticos', foreground='#777').pack(anchor='w', pady=(2,18))
        status = ttk.LabelFrame(outer, text='Conexões', padding=12); status.pack(fill='x')
        self.lmu_label = ttk.Label(status, text='LMU: aguardando leitor validado'); self.lmu_label.pack(anchor='w')
        self.pad_label = ttk.Label(status, text='DualSense: desconectado'); self.pad_label.pack(anchor='w', pady=(5,0))
        controls = ttk.LabelFrame(outer, text='Intensidade máxima', padding=12); controls.pack(fill='x', pady=14)
        self.vars = {}
        for key, label, initial in [('r2_max','R2 • Acelerador',42),('l2_max','L2 • Freio',42),('rumble_max','Vibração • Controle de tração',18)]:
            row=ttk.Frame(controls); row.pack(fill='x', pady=5)
            ttk.Label(row,text=label,width=30).pack(side='left')
            var=tk.IntVar(value=initial); self.vars[key]=var
            ttk.Scale(row,from_=0,to=100,variable=var,orient='horizontal').pack(side='left',fill='x',expand=True,padx=10)
            ttk.Label(row,textvariable=var,width=4).pack(side='right')
        self.enabled=tk.BooleanVar(value=False)
        ttk.Checkbutton(outer,text='Ativar feedback (bloqueado até a telemetria LMU ser validada)',variable=self.enabled,command=self.toggle).pack(anchor='w',pady=(0,10))
        actions=ttk.Frame(outer); actions.pack(fill='x')
        ttk.Button(actions,text='Conectar DualSense',command=self.detect).pack(side='left')
        ttk.Button(actions,text='Parar / neutralizar',command=self.stop).pack(side='left',padx=8)
        telemetry=ttk.LabelFrame(outer,text='Telemetria ao vivo',padding=12); telemetry.pack(fill='x',pady=14)
        self.values=ttk.Label(telemetry,text='Acelerador: —    Freio: —    RPM: —    Velocidade: —',font=('Consolas',11)); self.values.pack(anchor='w')
        note=('Modo seguro: o DualSense pode ser detectado por USB ou Bluetooth. '
              'O envio de efeitos fica bloqueado até o leitor de memória LMU ser validado para a versão instalada.')
        ttk.Label(outer,text=note,wraplength=690,foreground='#9a6b19').pack(anchor='w',pady=8)

    def toggle(self):
        self.settings.enabled=False
        self.enabled.set(False)
        messagebox.showinfo('Modo seguro','O feedback permanece bloqueado até a validação do leitor LMU. O controle não receberá efeitos de uma telemetria simulada.')

    def detect(self):
        if self.controller.connect():
            self.pad_label.config(text=f'DualSense: conectado via {self.controller.connection_type}')
        else:
            self.pad_label.config(text='DualSense: '+self.controller.error)

    def stop(self):
        self.enabled.set(False); self.settings.enabled=False
        self.engine.reset(); self.controller.stop()
        self.pad_label.config(text='DualSense: efeitos parados')

    def refresh(self):
        data=self.reader.read()
        if data.error: self.lmu_label.config(text='LMU: '+data.error)
        self.values.config(text=f'Acelerador: {data.throttle:.0%}    Freio: {data.brake:.0%}    RPM: {data.rpm:.0f}    Velocidade: {data.speed_kph:.1f} km/h')
        self.settings.r2_max=self.vars['r2_max'].get()/100
        self.settings.l2_max=self.vars['l2_max'].get()/100
        self.settings.rumble_max=self.vars['rumble_max'].get()/100
        self.root.after(250,self.refresh)

    def close(self):
        self.stop(); self.reader.close(); self.root.destroy()

def main():
    root=tk.Tk(); App(root); root.mainloop()
