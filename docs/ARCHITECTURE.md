# Arquitetura técnica

## Resistência adaptativa progressiva

Os valores dos pedais do Fanatec CSL DD (ou, como fallback, as entradas do LMU) são normalizados de 0 a 1.

- R2 recebe a curva progressiva do acelerador.
- L2 recebe a curva progressiva do freio.
- A potência da curva é configurável entre 1.0 e 3.0.
- Os limites máximos de R2 e L2 são controles separados.
- O motor aplica suavização para não produzir mudanças bruscas.

A força calculada é convertida para 0–255 e enviada ao modo Rigid do DualSense pelo parâmetro de força do gatilho. O aplicativo atualiza esse valor enquanto o pedal se move. A API pydualsense documenta Rigid como resistência contínua e os parâmetros de força como campos do relatório HID.

**Limite:** esse método altera a força contínua ao longo do tempo com base no pedal. Não programa, por si só, uma tabela nativa de resistência diferente para cada posição interna do gatilho. O resultado deve ser calibrado no controle real.

## Pipeline

1. FanatecInput lê os eixos de pedais.
2. TelemetryReader fornece dados do carro quando estiver validado.
3. FeedbackEngine escolhe Fanatec como fonte de pedal quando acelerador e freio estão mapeados; caso contrário, usa entradas de pedal do LMU.
4. O motor calcula as curvas progressivas de R2 e L2 e os canais independentes dos motores esquerdo/direito.
5. O adaptador DualSense atualiza os efeitos em tempo real.
6. Perda da fonte ou comando Parar neutraliza os efeitos.

## Segurança

- Não envia torque nem comandos ao CSL DD.
- Não altera acelerador ou freio no jogo.
- Força máxima limitada a 100% da faixa da aplicação.
- Começar com intensidade moderada e aumentar em testes curtos.
- Perda da fonte de entrada ou comando Parar neutraliza gatilhos e motores.
