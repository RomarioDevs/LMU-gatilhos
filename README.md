# LMU DualSense Feedback

Aplicativo desktop para transformar entradas do **Fanatec CSL DD** e dados do **Le Mans Ultimate** em resistência progressiva nos gatilhos R2/L2 e vibração no **PS5 DualSense**.

## Resistência progressiva nos gatilhos

- R2 recebe a resistência do acelerador.
- L2 recebe a resistência do freio.
- A força é atualizada em tempo real conforme a posição dos pedais.
- Pedal solto: resistência desligada.
- Meio curso: resistência intermediária.
- Fim do curso: chega ao limite de força configurado.
- O ajuste **Progressividade da resistência** muda a curva: 1.0 é quase linear; valores maiores concentram mais força perto do fim do pedal.
- Os níveis máximos de R2 e L2 são configuráveis separadamente.

O adaptador usa o modo de resistência contínua Rigid do DualSense e atualiza sua força continuamente. Isso cria uma resistência progressiva comandada pelo pedal Fanatec/LMU; não é uma medição física em newtons nem uma curva nativa multizona calibrada pelo firmware.

## Integração Fanatec

- Lê os eixos da base CSL DD no Windows por SDL/DirectInput (somente leitura).
- Permite mapear os eixos reais de acelerador e freio para R2 e L2.
- Salva o mapeamento e a opção de inversão.
- Não envia comandos nem interfere no force feedback da base Fanatec.

## Vibração e telemetria

Os canais de vibração estão preparados para RPM, perda de aderência, ABS, controle de tração, superfície, suspensão, zebra e impactos. O leitor de memória compartilhada LMU ainda precisa ser validado para a versão instalada. Esses eventos não devem ser considerados ativos até a integração de telemetria real estar concluída.

## Instalação

1. Conecte a base CSL DD por USB e os pedais à base.
2. Ligue o CSL DD em modo PC e confirme que aparece no Windows.
3. Execute `install.bat`.
4. Abra o LMU e entre na pista.
5. Execute `run.bat`.
6. Conecte o DualSense, mapeie os eixos de acelerador e freio e ajuste a força/progressividade.

Comece com forças baixas e aumente em sessões curtas. Se os gatilhos ficarem desconfortáveis, reduza os controles R2/L2 ou pressione Parar.

## Desenvolvimento

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m app
python -m unittest discover -s tests
```
