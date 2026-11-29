# LMU DualSense Feedback

Aplicativo desktop para Windows que transforma dados de telemetria do **Le Mans Ultimate** em resistência adaptativa nos gatilhos L2/R2 e vibração no **PS5 DualSense**.

> **Estado: fundação do MVP publicada.** A interface, o motor de mapeamento e o adaptador HID estão no repositório. O leitor de telemetria ainda está em modo seguro (placeholder): os efeitos não serão acionados por dados fictícios. É necessária validação em Windows com o jogo e o controle reais.

## O que já está implementado

- Interface desktop em Tkinter com controles de intensidade e estado de conexão.
- Motor de feedback independente da interface, com suavização e limites.
- Adaptador DualSense usando `pydualsense 0.7.5`: detecção automática de USB/Bluetooth, resistência contínua Rigid em L2/R2 e motores de vibração.
- Neutralização dos efeitos ao parar ou fechar o aplicativo.
- Testes unitários do mapeamento de sinais.
- Documentação de arquitetura e configuração do LMU.

## O que falta antes de usar em pista

- Implementar e validar o layout binário de `LMU_Data` contra o header SharedMemoryInterface da versão instalada do LMU.
- Integrar o leitor ao loop de feedback e testar perda de telemetria/pausa.
- Testar os efeitos físicos em USB e Bluetooth; calibrar forças e limites em pista.
- Adicionar efeitos específicos de ABS, TC, zebras e impactos apenas quando os sinais estiverem comprovados.

## Arquitetura

```text
Le Mans Ultimate
  └─ Shared Memory (LMU_Data)
       └─ TelemetryReader ──> TelemetrySnapshot
                                └─ FeedbackEngine
                                     ├─ TriggerEffect (L2/R2)
                                     └─ Haptics (rumble)
                                          └─ DualSenseAdapter (HID)
                                               └─ DualSense PS5
```

## Requisitos

- Windows 10/11 x64
- Python 3.11+
- Le Mans Ultimate atualizado
- DualSense original (USB e Bluetooth detectados automaticamente pelo backend HID)

## Instalação

1. Instale Python 3.11 ou superior.
2. Clone este repositório.
3. Execute `install.bat`.
4. Execute `run.bat`.
5. No LMU, habilite **Settings → Gameplay → Enable Plugins** e reinicie o jogo.

## Segurança

- O programa não injeta comandos de aceleração/freio no jogo.
- Intensidades são limitadas e configuráveis.
- O feedback fica desabilitado enquanto a telemetria real não estiver validada.
- Comece com intensidades baixas. Resistência excessiva pode cansar os dedos.

## Desenvolvimento

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m app
python -m unittest discover -s tests
```

Consulte [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) e [docs/SETUP_LMU.md](docs/SETUP_LMU.md).

## Referências

- [TeleMU](https://github.com/SeamusMullan/TeleMU) — referência para a estrutura de memória compartilhada do LMU.
- [pydualsense](https://github.com/flok/pydualsense) — comunicação HID com o DualSense.

Projeto independente, sem afiliação à Sony ou à Motorsport Games.
