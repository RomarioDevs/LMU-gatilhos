# LMU DualSense Feedback

Aplicativo desktop para transformar entradas do **Fanatec CSL DD** e dados do **Le Mans Ultimate** em resistência adaptativa nos gatilhos e vibração no **PS5 DualSense**.

## Integração Fanatec + DualSense

- Lê os eixos do Fanatec CSL DD no Windows por SDL/DirectInput (somente leitura).
- Permite mapear os eixos reais de acelerador e freio para R2 e L2.
- Salva o mapeamento dos eixos e a opção de inversão.
- Aplica resistência progressiva nos gatilhos: quanto mais o pedal é pressionado, maior a resistência configurada.
- Atualiza a resistência dinamicamente, acompanhando o movimento do pedal.
- Mantém os motores esquerdo e direito do DualSense como canais separados de vibração.

Os pedais conectados ao CSL DD pela porta RJ12 são lidos através da base, no mesmo dispositivo USB. A Fanatec informa que os pedais CSL padrão não funcionam como dispositivo USB independente; a conexão direta depende de acessórios/modelos compatíveis. Veja a documentação da Fanatec em [pedais e conectividade](https://www.fanatec.com/eu/en/explorer/products/racing-wheels-wheel-bases/cables-for-fanatec-hardware/).

## Efeitos dependentes da telemetria LMU

Os campos do motor de feedback já reservam canais para ABS, TC, escorregamento dos pneus, suspensão, zebra e impactos. Porém, o leitor LMU deste repositório ainda está em modo seguro e precisa ser validado com o layout SharedMemoryInterface da versão instalada. Portanto, até essa etapa, os gatilhos podem acompanhar os eixos mapeados do Fanatec, mas os efeitos de ABS/TC/suspensão/impacto não devem ser considerados ativos.

O programa não intercepta nem substitui o force feedback da base Fanatec. Ele lê os pedais e deixa o driver do CSL DD continuar controlando o motor do volante.

## Instalação

Requisitos: Windows 10/11 x64, Python 3.11+, driver Fanatec instalado e CSL DD em modo PC.

1. Conecte os pedais à base pelo cabo RJ12 e a base ao PC por USB.
2. Ligue o CSL DD em modo PC (LED vermelho) e confirme os eixos no Fanatec App/Control Panel.
3. Execute `install.bat`.
4. Execute `run.bat`.
5. Conecte o DualSense.
6. Na seção Fanatec, observe os eixos brutos enquanto pressiona cada pedal.
7. Selecione o eixo que corresponde ao acelerador e ao freio; marque Inverter quando o valor bruto cair no sentido contrário.
8. Ajuste a intensidade de R2/L2 e ative o feedback.

## Como funciona a resistência

R2 acompanha o acelerador e L2 acompanha o freio. A curva é progressiva, com menor resistência no começo do curso e aumento mais acentuado perto do fim. A escala de intensidade limita a força máxima enviada ao DualSense. Comece em valores moderados.

## Desenvolvimento

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m app
python -m unittest discover -s tests
```

Consulte [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) e [docs/SETUP_LMU.md](docs/SETUP_LMU.md).
