# Guia de Início Rápido

## Setup Inicial (Execute apenas uma vez)

### 1. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 2. Configurar API Key da OpenAI

1. Copie o arquivo de exemplo:
```bash
cp .env.example .env
```

2. Obtenha sua API key em: https://platform.openai.com/api-keys

3. Edite o arquivo `.env` e adicione sua chave:
```
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxx
```

## Uso

### Opção 1: Script de Exemplo (Recomendado para testar)

**Windows:**
```bash
example.bat
```

**Linux/Mac:**
```bash
chmod +x example.sh
./example.sh
```

### Opção 2: Comando Manual (Sem Tradução)

```bash
python main.py captions/setups-and-delay-captions.sbv
```

Isso irá criar o arquivo `output.mp3` com o áudio gerado (em português).

### Opção 2b: Com Tradução PT-BR → EN (RECOMENDADO!)

```bash
python main.py captions/setups-and-delay-captions.sbv --translate --keep-temp
```

Isso irá:
1. Traduzir cada segmento para inglês **de forma concisa**
2. GPT respeita limites de tempo automaticamente
3. Gerar áudio TTS em inglês **que cabe perfeitamente**
4. Criar `output.mp3` dublado em inglês **sem distorção**
5. Manter arquivos temporários para você verificar

**Por que --keep-temp?** Para inspecionar cada segmento e confirmar que está natural!

### Opção 3: Com Opções Personalizadas

```bash
# Traduzir para inglês com voz feminina nova
python main.py captions/setups-and-delay-captions.sbv --translate --voice nova

# Traduzir para espanhol
python main.py captions/setups-and-delay-captions.sbv --translate --target-lang Spanish

# Sem tradução, apenas usar voz feminina nova
python main.py captions/setups-and-delay-captions.sbv --voice nova

# Sem tradução, usar modelo HD (melhor qualidade, mais caro)
python main.py captions/setups-and-delay-captions.sbv --model tts-1-hd

# Especificar arquivo de saída
python main.py captions/setups-and-delay-captions.sbv -o meu-audio.mp3

# Traduzir + HD + Voz específica
python main.py captions/setups-and-delay-captions.sbv --translate --voice nova --model tts-1-hd -o output/resultado-en.mp3
```

## Processando Seus Próprios Arquivos

1. Coloque seu arquivo SBV na pasta `captions/`
2. Execute:
```bash
python main.py captions/seu-arquivo.sbv -o output/seu-audio.mp3
```

## Vozes Disponíveis

Teste diferentes vozes para encontrar a que mais gosta:

- `--voice alloy` - Neutra, versátil
- `--voice echo` - Masculina clara
- `--voice fable` - Britânica expressiva
- `--voice onyx` - Masculina profunda (padrão)
- `--voice nova` - Feminina energética
- `--voice shimmer` - Feminina suave

## Tradução Automática

Use `--translate` para traduzir suas legendas antes de gerar o áudio:

**🆕 NOVA ABORDAGEM: Tradução Concisa Inteligente!**

O sistema agora traduz **respeitando limites de tempo**:
- GPT calcula quantos caracteres cabem no timestamp
- Traduz de forma concisa mas mantendo significado
- Áudio TTS **já cabe no tempo sem distorção!** 🎯

```bash
# PT-BR → EN (padrão) - Tradução Concisa
python main.py captions/exemplo.sbv --translate

# PT-BR → ES (espanhol) - Tradução Concisa
python main.py captions/exemplo.sbv --translate --target-lang Spanish

# PT-BR → FR (francês) - Tradução Concisa
python main.py captions/exemplo.sbv --translate --target-lang French
```

**Ajuste fino (se necessário):**

```bash
# Traduções mais conservadoras (menos caracteres)
python main.py captions/exemplo.sbv --translate --chars-per-second 15

# Traduções mais relaxadas (mais caracteres)
python main.py captions/exemplo.sbv --translate --chars-per-second 20

# Usar ajuste leve da OpenAI se necessário (0.9x-1.3x, natural)
python main.py captions/exemplo.sbv --translate --use-openai-speed
```

**Resultado esperado:**
```
[42/119] mecânica que é quase necessária...
         → mechanic that's almost... ✓ 68/75 chars
```
= Tradução dentro do limite, voz natural! 🎉

## Estrutura de Saída

```
lives_dub/
├── output.mp3              # Áudio final gerado
├── temp_audio/             # Arquivos temporários (deletados automaticamente)
│   ├── segment_0001.mp3
│   ├── segment_0002.mp3
│   └── ...
└── output/                 # Pasta recomendada para seus arquivos finais
```

## Dicas

1. **Primeira execução**: Use o arquivo de exemplo para testar
2. **Custos**: O modelo `tts-1` é mais barato e rápido, use `tts-1-hd` apenas para qualidade final
3. **Preview**: Use `--keep-temp` para manter os arquivos de áudio individuais e conferir
4. **Vozes**: Experimente diferentes vozes, cada uma tem personalidade única

## Troubleshooting Rápido

### "OPENAI_API_KEY not found"
- Você esqueceu de criar o arquivo `.env`
- Copie `.env.example` para `.env` e adicione sua chave

### "FFmpeg not found"
- Instale o FFmpeg: https://ffmpeg.org/download.html
- No Windows, adicione ao PATH do sistema

### Áudio muito rápido ou devagar
- Normal! O TTS pode ser mais rápido ou lento que o timing original
- Os silêncios entre segmentos respeitam o timing do SBV

## Próximos Passos

Depois de processar seu primeiro arquivo:
- Experimente diferentes vozes
- Compare qualidade tts-1 vs tts-1-hd
- Processe seus próprios arquivos SBV
- Ajuste o timing no SBV se necessário

## Suporte

Se encontrar problemas:
1. Verifique se instalou as dependências: `pip install -r requirements.txt`
2. Verifique se o FFmpeg está instalado: `ffmpeg -version`
3. Verifique se a API key está correta no `.env`
4. Leia o README.md completo para mais detalhes
