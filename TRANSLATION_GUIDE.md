# Exemplo de Fluxo com Tradução

## Cenário
Você tem um vídeo em português com legendas SBV e quer criar uma versão dublada em inglês.

## Passo a Passo

### 1. Preparação

Certifique-se de ter:
- ✅ Arquivo SBV com legendas em português
- ✅ Chave da API OpenAI configurada no `.env`
- ✅ Dependências instaladas (`pip install -r requirements.txt`)

### 2. Processo de Conversão

```bash
python main.py captions/seu-video.sbv --translate --voice nova -o output/video-dubbed-en.mp3
```

### 3. O que acontece internamente

```
┌─────────────────────────────────────────────────────────────┐
│ 1. PARSE DO SBV                                             │
│    ├─ Lê o arquivo SBV                                      │
│    ├─ Extrai timestamps e textos                            │
│    └─ 119 segmentos encontrados                             │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. TRADUÇÃO (GPT-4o-mini)                                   │
│    ├─ Agrupa textos em lotes de 10                          │
│    ├─ Envia para GPT: "Traduza PT-BR → EN"                  │
│    ├─ Mantém tom e naturalidade                             │
│    └─ 119 segmentos traduzidos                              │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. GERAÇÃO DE TTS                                           │
│    ├─ Para cada segmento traduzido                          │
│    ├─ Gera áudio com voz "nova" em inglês                   │
│    ├─ Salva em temp_audio/segment_XXXX.mp3                  │
│    └─ 119 arquivos de áudio criados                         │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. CONCATENAÇÃO                                             │
│    ├─ Ordena por timestamp                                  │
│    ├─ Insere silêncio entre segmentos conforme necessário   │
│    ├─ Concatena todos os áudios                             │
│    └─ Salva: output/video-dubbed-en.mp3                     │
└─────────────────────────────────────────────────────────────┘
```

### 4. Resultado

Você terá um arquivo MP3 com:
- ✅ Áudio em inglês (dublado)
- ✅ Timing sincronizado com o vídeo original
- ✅ Mantém os silêncios entre falas
- ✅ Pronto para substituir o áudio original

## Exemplos Reais

### Exemplo 1: Canal de Gaming (PT → EN)
```bash
python main.py captions/gameplay-tutorial.sbv \
    --translate \
    --voice onyx \
    --model tts-1-hd \
    -o output/gameplay-tutorial-en.mp3
```

### Exemplo 2: Tutorial Educativo (PT → ES)
```bash
python main.py captions/tutorial-python.sbv \
    --translate \
    --target-lang Spanish \
    --voice nova \
    -o output/tutorial-python-es.mp3
```

### Exemplo 3: Review de Produto (PT → EN + HD)
```bash
python main.py captions/product-review.sbv \
    --translate \
    --voice shimmer \
    --model tts-1-hd \
    -o output/product-review-en-hd.mp3
```

## Estimativa de Custos

Para o arquivo de exemplo (setups-and-delay-captions.sbv):
- **Caracteres totais**: ~58.000
- **Segmentos**: 119

### Custos detalhados:
```
Tradução (GPT-4o-mini):
  - Input: ~58k caracteres ÷ 4 = ~14.5k tokens
  - Output: ~14.5k tokens (similar ao input)
  - Custo: ~$0.002 (entrada) + ~$0.009 (saída) = ~$0.01

TTS (modelo standard):
  - 58k caracteres × $0.015/1k = $0.87

TTS (modelo HD):
  - 58k caracteres × $0.030/1k = $1.74

TOTAL ESTIMADO:
  - Com TTS standard: $0.01 + $0.87 = ~$0.88
  - Com TTS HD: $0.01 + $1.74 = ~$1.75
```

## Dicas de Uso

### 1. Teste primeiro com poucos segmentos
Use `--keep-temp` para verificar a qualidade antes de processar tudo:
```bash
# Processa apenas os primeiros 5 minutos para teste
python main.py captions/teste-pequeno.sbv --translate --keep-temp
```

### 2. Escolha a voz adequada ao conteúdo
- **Gaming/Tour**: `onyx` (masculina energética)
- **Tutorial/Educativo**: `alloy` ou `echo` (neutra/clara)
- **Review/Vlog**: `nova` ou `shimmer` (feminina natural)

### 3. Balance custo vs qualidade
- **Para testes**: Use `tts-1` (mais rápido, mais barato)
- **Para publicação**: Use `tts-1-hd` (melhor qualidade)

### 4. Mantenha arquivos temporários para ajustes
Se quiser ajustar manualmente algum segmento:
```bash
python main.py captions/video.sbv --translate --keep-temp
# Depois você pode substituir segmentos específicos em temp_audio/
```

## Troubleshooting

### "Tradução está estranha/robótica"
- O GPT-4o-mini geralmente mantém naturalidade
- Se necessário, edite o prompt em `translator.py`
- Ou traduza manualmente alguns segmentos importantes

### "Áudio muito rápido ou lento"
- Normal! TTS pode ter ritmo diferente do original
- Você pode ajustar timestamps no SBV se necessário
- Ou use ferramentas de edição de áudio depois

### "Erro de timeout na tradução"
- Reduza o `batch_size` em `translator.py` (linha 68)
- De 10 para 5 ou menos

### "Custo muito alto"
- Processe apenas partes importantes
- Use `tts-1` ao invés de `tts-1-hd`
- Considere reduzir o número de segmentos no SBV
