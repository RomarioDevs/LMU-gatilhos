# Arquitetura técnica

## Decisões

- **Python + Tkinter** no MVP: aplicação desktop leve, sem servidor local ou navegador.
- **Telemetria desacoplada**: leitor de memória compartilhada publica snapshots imutáveis.
- **Motor de feedback puro**: recebe throttle/brake/slip e produz parâmetros de efeito; pode ser testado sem controle conectado.
- **Adaptador DualSense isolado**: única camada que conhece a biblioteca HID. O primeiro adaptador é deliberadamente conservador; a API pública da biblioteca precisa ser validada no Windows antes de ativar efeitos reais.
- **USB e Bluetooth**: seleção automática pelo driver HID. USB é o transporte de referência para validação; Bluetooth fica sujeito às limitações do driver/firmware.

## Loop de dados

1. A cada 10–20 ms, o leitor consulta LMU_Data.
2. Verifica se o jogo está ativo e se existe veículo do jogador.
3. Extrai throttle, brake, RPM, velocidade, aceleração local e grip fraction das quatro rodas.
4. O FeedbackEngine normaliza os sinais, aplica zona morta, filtro exponencial e limites de intensidade.
5. O adaptador atualiza gatilhos/hápticos em taxa limitada (alvo inicial: 50 Hz).
6. Se a telemetria ficar obsoleta por 500 ms, desconectar, pausar ou encerrar, envia neutralização.

## Mapeamento inicial

- R2: resistência aumenta gradualmente com throttle; não representa força real do motor, é um perfil tátil configurável.
- L2: resistência aumenta com brake; pulsações de ABS só devem ser ligadas quando existir sinal confiável.
- Grip: vibração curta e suave quando a fração de escorregamento das rodas ultrapassa o limiar, com histerese para evitar ruído.
- Impacto/zebra: fase posterior, após validar os campos e evitar alertas falsos.

## Segurança e limites

- Não escreve em controles virtuais nem altera entradas do jogo.
- Nunca automatiza aceleração/frenagem.
- Efeitos desligados por padrão até o usuário clicar em Conectar e habilitar feedback.
- Em qualquer erro, tenta neutralizar efeitos e informa o estado.
- Não usar intensidade alta por longos períodos.

## Próximas etapas

1. Validar o layout oficial de SharedMemoryInterface da versão instalada do LMU.
2. Validar USB e Bluetooth em Windows com o DualSense original.
3. Confirmar suporte real a gatilhos adaptativos na biblioteca HID; se necessário substituir por backend nativo HID.
4. Ajustar curvas com telemetria gravada e sessões curtas em pista.
5. Adicionar empacotamento instalável e perfis GT3/Hypercar/LMP2.
