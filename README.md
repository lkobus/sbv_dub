# SBV to Audio Converter

Converte arquivos de legenda SBV (SubViewer) em áudio usando Text-to-Speech da OpenAI.

## Funcionalidades

- ✅ Parse de arquivos SBV com timestamps
- ✅ **Tradução automática usando GPT (PT-BR → EN ou outros idiomas)**
- ✅ **Tradução concisa que respeita limites de tempo (evita distorção!)**
- ✅ Geração de áudio TTS usando OpenAI API
- ✅ Ajuste leve de velocidade via OpenAI (opcional, 0.9x-1.3x)
- ✅ Concatenação de áudios respeitando os timestamps originais
- ✅ Inserção automática de silêncio entre segmentos
- ✅ Múltiplas vozes disponíveis
- ✅ Suporte a modelos TTS standard e HD

## Requisitos

- Python 3.8+
- FFmpeg instalado no sistema
- Chave de API da OpenAI

## Instalação

1. Clone ou baixe este repositório

2. Instale as dependências:
```bash
pip install -r requirements.txt
```

3. Configure sua chave de API da OpenAI:
```bash
# Copie o arquivo de exemplo
cp .env.example .env

# Edite o arquivo .env e adicione sua chave
# OPENAI_API_KEY=sk-...
```

## Uso

### Uso Básico

```bash
python main.py captions/setups-and-delay-captions.sbv
```

Isso irá:
1. Ler o arquivo SBV
2. Gerar um arquivo MP3 para cada segmento de texto
3. Concatenar todos os áudios respeitando os timestamps
4. Salvar o resultado em `output.mp3`

### Com Tradução (PT-BR → EN)

```bash
python main.py captions/setups-and-delay-captions.sbv --translate
```

Isso irá:
1. Ler o arquivo SBV
2. **Traduzir cada segmento de Português para Inglês usando GPT**
3. Gerar áudio TTS em inglês
4. Concatenar e salvar em `output.mp3`

### Opções Avançadas

```bash
python main.py <arquivo.sbv> [opções]

Opções:
  -o, --output OUTPUT       Arquivo de saída (padrão: output.mp3)
  --temp-dir DIR           Diretório temporário para segmentos de áudio
  --voice VOICE            Voz do TTS: alloy, echo, fable, onyx, nova, shimmer
  --model MODEL            Modelo TTS: tts-1 (rápido) ou tts-1-hd (qualidade)
  --keep-temp              Manter arquivos temporários após processamento
  
  # Tradução Inteligente
  --translate              Ativar tradução antes do TTS
  --source-lang LANG       Idioma de origem (padrão: Portuguese)
  --target-lang LANG       Idioma de destino (padrão: English)
  --translation-model MODEL Modelo GPT (padrão: gpt-4o-mini)
  --chars-per-second FLOAT Taxa de fala esperada (padrão: 18.0 chars/sec)
  
  # Ajuste de Velocidade (Opcional)
  --use-openai-speed       Usar ajuste leve de velocidade da OpenAI (0.9x-1.3x)
```

### Exemplos

```bash
# Traduzir PT-BR para EN com voz feminina
python main.py captions/exemplo.sbv --translate --voice nova

# Traduzir e usar modelo HD
python main.py captions/exemplo.sbv --translate --model tts-1-hd

# Traduzir PT para ES (espanhol)
python main.py captions/exemplo.sbv --translate --target-lang Spanish

# Usar voz feminina nova sem tradução
python main.py captions/exemplo.sbv --voice nova

# Usar modelo HD para melhor qualidade sem tradução
python main.py captions/exemplo.sbv --model tts-1-hd

# Especificar arquivo de saída
python main.py captions/exemplo.sbv -o audio/resultado.mp3

# Manter arquivos temporários para debug
python main.py captions/exemplo.sbv --keep-temp

# Combinação completa: Tradução + HD + Voz específica
python main.py captions/exemplo.sbv --translate --model tts-1-hd --voice nova -o output/final-en.mp3
```

## Vozes Disponíveis

- **alloy** - Voz neutra versátil
- **echo** - Voz masculina clara
- **fable** - Voz britânica expressiva
- **onyx** (padrão) - Voz masculina profunda
- **nova** - Voz feminina energética
- **shimmer** - Voz feminina suave

## Estrutura do Projeto

```
lives_dub/
├── captions/                    # Arquivos SBV
│   └── setups-and-delay-captions.sbv
├── sbv_to_audio/               # Módulos do projeto
│   ├── __init__.py
│   ├── sbv_parser.py           # Parser de arquivos SBV
│   ├── translator.py           # Tradução com GPT (NOVO!)
│   ├── tts_generator.py        # Geração de TTS com OpenAI
│   └── audio_concatenator.py   # Concatenação de áudios
├── main.py                     # Script principal
├── requirements.txt            # Dependências Python
├── .env.example               # Exemplo de configuração
├── README.md                  # Documentação
├── QUICKSTART.md              # Guia rápido
├── example.bat                # Script de exemplo (Windows)
├── example.sh                 # Script de exemplo (Linux/Mac)
├── example_translate.bat      # Script com tradução (Windows)
└── example_translate.sh       # Script com tradução (Linux/Mac)
```

## Como Funciona

### 1. Parse do SBV

O arquivo SBV é parseado para extrair:
- Timestamp de início (em milissegundos)
- Timestamp de fim
- Texto do segmento

Exemplo de formato SBV:
```
0:00:00.000,0:00:06.840
Hey everyone, today I'm bringing
a quick discussion about setup

0:00:06.840,0:00:10.980
and it's a mechanic that's almost mandatory
```

### 2. Tradução Inteligente (Opcional)

Se `--translate` estiver ativado:
- **Calcula quantos caracteres cabem no tempo disponível** (baseado em taxa de fala)
- Envia para GPT-4o-mini com **instruções para ser conciso**
- GPT traduz mantendo significado mas ajustando comprimento
- Processa em lotes de 10 segmentos para eficiência
- Mostra quantos caracteres foram usados vs. limite

**Exemplo:**
```
[42/119] mecânica que é quase necessária...
         → mechanic that's almost mandatory... ✓ 68/75 chars
```

Isso evita traduções longas que precisariam de ajuste de velocidade!

### 3. Geração de TTS

Para cada segmento de texto (original ou traduzido conciso):
- Chama a API da OpenAI Text-to-Speech
- Salva o áudio como arquivo MP3 temporário
- Opcionalmente usa **ajuste leve de velocidade da OpenAI** (se `--use-openai-speed`)
- Mantém referência ao timestamp original

**Ajuste de Velocidade (Opcional):**
Se usar `--use-openai-speed`:
- Usa o parâmetro `speed` nativo da OpenAI API
- Limita ajustes entre 0.9x e 1.3x (soa natural)
- Não usa pós-processamento que distorce o áudio

**Vantagem da tradução concisa:**
Como o GPT já traduziu com limite de caracteres, o áudio TTS normalmente cabe perfeitamente no tempo **sem precisar de ajuste**! 🎯

### 4. Concatenação com Timing

- Ordena os segmentos por timestamp
- Insere silêncio entre segmentos quando necessário
- Concatena todos os áudios respeitando o timing original
- Exporta um único arquivo MP3 final

## Nova Abordagem: Tradução Concisa

### Por que não ajustamos velocidade depois?

**Problema Antigo:**
- TTS gera áudio em velocidade natural
- Áudio pode ser mais longo que o timestamp
- Ajustar velocidade pós-processamento **distorce a voz** 😖

**Solução Nova:**
- GPT traduz **já respeitando limite de caracteres**
- Limite calculado baseado na duração do timestamp
- Áudio TTS gerado **já cabe no tempo**
- **Sem distorção!** 🎯

### Como Funciona

**1. Cálculo do limite:**
```
Duração do timestamp: 4.14 segundos
Taxa de fala: 18 chars/segundo
Limite = 4.14 × 18 × 0.9 = 67 caracteres (com 10% de margem)
```

**2. Instrução ao GPT:**
```
"Traduza este texto para inglês.
IMPORTANTE: Máximo 67 caracteres (incluindo espaços).
Priorize brevidade mantendo o significado."
```

**3. Resultado:**
```
Original PT: "mecânica que é quase necessária para a gente tá 
              jogando de seed e tipo principalmente pra" (89 chars)
              
Traduzido EN: "mechanic that's almost mandatory when playing seed 
               especially for" (68 chars) ✓
```

### Controlando o Limite

**Taxa de fala padrão:** 18 chars/segundo (inglês natural)

**Ajustar se necessário:**
```bash
# Mais conservador (mais compacto)
python main.py arquivo.sbv --translate --chars-per-second 15

# Mais relaxado (permite textos maiores)
python main.py arquivo.sbv --translate --chars-per-second 20
```

### Ajuste Leve Opcional

Se mesmo com tradução concisa precisar de pequeno ajuste:

```bash
python main.py arquivo.sbv --translate --use-openai-speed
```

Isso usa o parâmetro `speed` nativo da OpenAI:
- **Limita ajuste entre 0.9x e 1.3x** (soa natural)
- Sem pós-processamento que distorce
- Apenas para casos extremos

**Na prática:** Com tradução concisa, raramente necessário! 🎉

## Custos

### Text-to-Speech (TTS)
A API da OpenAI cobra por caractere processado:
- **tts-1**: $0.015 / 1K caracteres
- **tts-1-hd**: $0.030 / 1K caracteres

### Tradução (GPT)
Se usar `--translate`:
- **gpt-4o-mini**: ~$0.150 / 1M tokens de entrada, ~$0.600 / 1M tokens de saída
- Para textos típicos: ~$0.01-0.05 por arquivo completo

### Exemplo Total
Arquivo com 10.000 caracteres:
- **Sem tradução**: $0.15 (TTS standard) ou $0.30 (TTS HD)
- **Com tradução**: $0.15 + ~$0.02 (GPT) = ~$0.17 total (TTS standard)

## Troubleshooting

### Erro: OPENAI_API_KEY not found
- Verifique se o arquivo `.env` existe
- Certifique-se de que a chave está no formato: `OPENAI_API_KEY=sk-...`

### Erro ao concatenar áudios
- Verifique se o FFmpeg está instalado: `ffmpeg -version`
- No Windows, adicione FFmpeg ao PATH do sistema

### Áudios fora de sincronia
- Verifique se os timestamps no arquivo SBV estão corretos
- Use `--keep-temp` para inspecionar os arquivos intermediários

## Licença

MIT License

## Contribuições

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues ou pull requests.
