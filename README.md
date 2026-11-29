# LMU DualSense Feedback

Aplicativo para Windows que conecta a telemetria do **Le Mans Ultimate** aos gatilhos adaptativos e ao feedback háptico do controle **PS5 DualSense**.

> Estado: MVP inicial em desenvolvimento. O modo de telemetria e a comunicação com o controle precisam ser validados em uma máquina Windows com LMU e DualSense reais. Nenhum efeito é enviado ao controle até o usuário ativar a conexão.

## Objetivos

- Ler telemetria oficial compartilhada pelo LMU (buffer `LMU_Data`).
- Ajustar resistência adaptativa de R2 (acelerador) e L2 (freio).
- Produzir efeitos hápticos filtrados para ABS, controle de tração e zebras/impactos quando os sinais estiverem disponíveis.
- Funcionar por USB e Bluetooth, respeitando as limitações HID do Windows e da biblioteca escolhida.
- Oferecer perfis por classe de carro, intensidade, zona morta, suavização e botão de parada segura.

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

A UI é desacoplada do loop de telemetria. O motor de feedback limita a frequência de atualização, suaviza sinais, aplica histerese e envia neutralização ao desconectar ou parar.

## Requisitos

- Windows 10/11 x64
- Python 3.11+
- Le Mans Ultimate atualizado
- DualSense original
- USB recomendado para a primeira validação; Bluetooth é suportado pela biblioteca HID, mas recursos hápticos e gatilhos podem variar conforme firmware, driver e transporte.

## Instalação

1. Instale Python 3.11 ou superior.
2. Clone este repositório.
3. Execute `install.bat`.
4. Execute `run.bat`.
5. No LMU, habilite **Settings → Gameplay → Enable Plugins** e reinicie o jogo para publicar a memória compartilhada.

## Segurança

- O aplicativo nunca injeta comandos de aceleração/freio no jogo.
- O software apenas lê telemetria e controla os efeitos físicos do DualSense.
- Ao perder telemetria, fechar a janela ou pressionar Parar, os gatilhos devem voltar ao estado neutro e a vibração deve cessar.
- Comece com intensidades baixas. Resistência excessiva pode cansar os dedos e prejudicar a condução.

## Limitações conhecidas

- A leitura de `LMU_Data` depende do layout de memória da versão instalada do jogo. O leitor deve validar tamanho/versão antes de interpretar a estrutura.
- A biblioteca Python `pydualsense` declara os gatilhos adaptativos como recurso em desenvolvimento. O adaptador isola essa dependência para permitir substituir a implementação por HID nativo caso necessário.
- O ABS/TC só podem gerar efeitos dedicados se a versão do buffer expuser os respectivos estados ou se forem inferidos com segurança a partir de outros sinais.
- O aplicativo ainda não foi testado em hardware real nesta etapa de criação remota.

## Desenvolvimento

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m app
```

Veja [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) e [docs/SETUP_LMU.md](docs/SETUP_LMU.md).

## Créditos e referências

- [TeleMU](https://github.com/SeamusMullan/TeleMU) — referência pública para layout de memória compartilhada LMU.
- [pydualsense](https://github.com/flok/pydualsense) — controle HID DualSense em Python.
- [Documentação LMU Shared Memory](https://racesimtools.com/lmu-director/documentation/shared-memory).

Este projeto é independente e não é afiliado à Sony nem à Motorsport Games.
