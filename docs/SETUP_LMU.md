# Configuração do LMU e Fanatec CSL DD

## Fanatec

1. Instale o driver/Fanatec App atual e confirme que o CSL DD funciona no painel de controle.
2. Use o modo PC da base (LED vermelho).
3. Conecte os pedais à entrada PEDAL da base usando o cabo RJ12, caso utilize esse caminho.
4. Conecte a base ao computador por USB.
5. Abra o programa e observe os valores brutos dos eixos.
6. Mapeie os eixos de acelerador e freio na interface. Inverta o eixo se a leitura diminuir ao pressionar o pedal.

A documentação da Fanatec explica que a base agrega os sinais dos pedais conectados por RJ12 e os envia ao PC pela conexão USB. Pedais CSL padrão não possuem USB próprio; a conexão independente depende de acessórios ou versões compatíveis com USB.

## DualSense

1. Conecte o DualSense preferencialmente por USB no primeiro teste.
2. Clique em Conectar DualSense.
3. Ajuste R2/L2 em intensidade moderada.
4. Ative o feedback e pressione os pedais para conferir a resposta.

## Telemetria de carro do LMU

O leitor de memória compartilhada ainda precisa ser validado contra o header SharedMemoryInterface da instalação do jogo. Enquanto essa etapa não for concluída, ABS, TC, zebra, suspensão, impactos e FFB do LMU continuam desativados como sinais reais.

## Diagnóstico

- Fanatec não aparece: verifique driver, cabo USB e LED vermelho de modo PC.
- Eixo varia ao contrário: marque Inverter.
- Acelerador e freio usam o mesmo eixo: verifique a opção Combined Pedals no software Fanatec.
- DualSense não vibra: verifique conexão USB/Bluetooth e se outro software não está ocupando o controle.
- Resistência muito forte: reduza os sliders de R2/L2; não aumente a força máxima para compensar um mapeamento de eixo incorreto.
