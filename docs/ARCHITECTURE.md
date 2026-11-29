# Arquitetura técnica

## Fontes de entrada

### Fanatec CSL DD

O módulo app/fanatec.py localiza o dispositivo Fanatec exposto ao Windows e lê seus eixos/botões via SDL/DirectInput. É somente leitura: não envia comandos HID nem assume o force feedback da base.

A ordem dos eixos não é presumida. O usuário observa os valores brutos e seleciona qual eixo representa acelerador e freio. O mapeamento e a inversão são salvos no perfil local do usuário.

### Le Mans Ultimate

O modelo TelemetrySnapshot possui campos para RPM, grip/slip, ABS, TC, FFB, torque de direção, aceleração, suspensão, zebra e impacto. O leitor app/telemetry.py ainda precisa receber o layout SharedMemoryInterface correspondente à versão instalada do LMU antes que esses sinais sejam considerados reais.

## Pipeline

1. FanatecInput lê os eixos de pedais e volante.
2. TelemetryReader fornece sinais do veículo quando estiver validado.
3. FeedbackEngine prefere os valores dos pedais Fanatec quando mapeados; caso contrário, usa os valores de pedal do LMU.
4. R2 recebe uma curva progressiva do acelerador; L2 recebe uma curva progressiva do freio.
5. O adaptador DualSense ajusta a resistência dos gatilhos continuamente.
6. Os motores esquerdo/direito permanecem separados para distinguir eventos graves e agudos.
7. Se não houver fonte válida, o aplicativo neutraliza os efeitos.

## Perfil de sensação

- R2: curva progressiva do acelerador, com ajuste por intensidade.
- L2: curva progressiva do freio, com ajuste por intensidade.
- Canal grave: reservado para suspensão, piso e impactos.
- Canal agudo: reservado para pneus escorregando, ABS, TC e zebras.

O eixo de freio padrão é apenas posição do pedal. Em um pedal load-cell, a saída normalizada representa a força medida pela célula de carga; em um pedal potenciométrico, representa o curso/posição. A sensação no DualSense é uma simulação tátil configurável e não mede nem reproduz literalmente a força em newtons aplicada ao pedal.

## Segurança

- Não envia torque nem comandos ao CSL DD.
- Não altera acelerador ou freio no jogo.
- A resistência máxima é limitada e ajustável.
- Começar com intensidade moderada e aumentar em testes curtos.
- Perda da fonte de entrada ou comando Parar neutraliza os gatilhos e motores.
