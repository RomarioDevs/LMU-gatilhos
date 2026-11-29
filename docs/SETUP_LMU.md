# Configuração do Le Mans Ultimate

1. Abra o LMU.
2. Acesse **Settings → Gameplay**.
3. Ative **Enable Plugins**.
4. Feche e reinicie o jogo.
5. Inicie uma sessão e confirme que a memória compartilhada `LMU_Data` está disponível.
6. Inicie o aplicativo e verifique o estado da telemetria.

A opção de plugins é necessária para a interface de memória compartilhada documentada pela comunidade. O nome/caminho de opções pode mudar entre versões do jogo.

## Diagnóstico

- "LMU não detectado": confirme que o jogo está aberto, plugins habilitados e sessão carregada.
- "Sem veículo do jogador": entre na pista, não permaneça apenas no menu.
- "Controle não encontrado": teste primeiro via USB, feche Steam Input/DSX/DS4Windows temporariamente para evitar disputa do dispositivo.
- Se os gatilhos não responderem, não aumente a força: confirme o backend HID e o transporte primeiro.
