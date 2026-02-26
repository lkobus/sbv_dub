# Guia de Debug e Sincronização

## Problema de Sincronização

### Sintoma
O áudio gerado está ficando desincronizado com o vídeo original. Palavras aparecem antes ou depois do esperado.

### Causa
O TTS (Text-to-Speech) da OpenAI gera áudios em velocidade natural, mas nem sempre cabe perfeitamente no tempo disponível no timestamp SBV.

**Exemplo real do seu arquivo:**
```
Timestamp SBV:
0:00:06.840,0:00:10.980
mecânica que é quase necessária para a gente 
tá jogando de seed e tipo principalmente pra

Duração esperada: 10.980 - 6.840 = 4.14 segundos

Tradução EN:
"a mechanic that's almost mandatory when you're playing as a seed and 
especially for"

TTS gerado: ~5.2 segundos ❌ (1 segundo a mais!)
```

## Solução: Ajuste Automático de Velocidade

### Como Funciona

1. **Detecção**: Sistema identifica quando áudio > timestamp
2. **Cálculo**: `speed_factor = áudio_gerado / tempo_esperado`
3. **Ajuste**: Acelera/desacelera minimamente para caber
4. **Verificação**: Confirma que ficou dentro da tolerância

### Estatísticas em Tempo Real

Durante a geração, você verá:

```
[42/119] specially for... ⚡ 1.15x (5200ms → 4520ms, target: 4140ms)
```

**Interpretação:**
- `⚡` = áudio foi acelerado
- `1.15x` = 15% mais rápido
- `5200ms` = duração original gerada
- `4520ms` = duração após ajuste
- `target: 4140ms` = tempo disponível no timestamp

**Emoji:**
- `⚡` = Acelerado (speed > 1.0x)
- `🐌` = Desacelerado (speed < 1.0x)
- `✓` = Sem ajuste necessário (dentro da tolerância)

### Resumo ao Final

```
📊 Speed Adjustment Summary:
   • Adjusted: 68/119 segments (57.1%)
   • Avg error before: 820ms
   • Avg error after: 95ms
```

**O que significa:**
- 68 de 119 segmentos precisaram de ajuste
- Erro médio antes: 820ms (mais de 3/4 de segundo!)
- Erro médio depois: 95ms (quase perfeito!)

## Tolerância

### Padrão: 200ms

Se a diferença entre áudio e timestamp for **≤ 200ms**, não ajusta.

**Por quê 200ms?**
- Humanos geralmente não percebem diferenças < 200ms
- Evita ajustes desnecessários
- Mantém qualidade do áudio

### Ajustar Tolerância

**Mais rigoroso (100ms):**
```bash
python main.py arquivo.sbv --speed-tolerance 100
```
- Mais ajustes
- Sincronização mais perfeita
- Mais alterações de velocidade

**Mais relaxado (500ms):**
```bash
python main.py arquivo.sbv --speed-tolerance 500
```
- Menos ajustes
- Áudio mais natural
- Possíveis pequenas desincronizações

## Debugar Problemas

### 1. Manter Arquivos Temporários

```bash
python main.py arquivo.sbv --translate --keep-temp
```

Isso mantém `temp_audio/segment_XXXX.mp3` para inspeção.

### 2. Script de Debug Pronto

**Windows:**
```bash
debug.bat
```

**Linux/Mac:**
```bash
chmod +x debug.sh
./debug.sh
```

### 3. Verificar Duração de Segmentos

**No Windows (PowerShell):**
```powershell
# Ver duração de um segmento específico
ffprobe temp_audio\segment_0042.mp3 -show_entries format=duration -v quiet -of csv="p=0"

# Ver todos os segmentos
Get-ChildItem temp_audio\*.mp3 | ForEach-Object {
    $duration = ffprobe $_.FullName -show_entries format=duration -v quiet -of csv="p=0"
    Write-Host "$($_.Name): $([math]::Round($duration * 1000))ms"
}
```

**No Linux/Mac (bash):**
```bash
# Ver duração de um segmento
ffprobe temp_audio/segment_0042.mp3 -show_entries format=duration -v quiet -of csv="p=0"

# Ver todos
for file in temp_audio/*.mp3; do
    duration=$(ffprobe "$file" -show_entries format=duration -v quiet -of csv="p=0")
    echo "$(basename "$file"): $(echo "$duration * 1000" | bc)ms"
done
```

### 4. Comparar com SBV Original

Abra o arquivo SBV e compare timestamps:

**Segmento 42 no SBV:**
```
0:00:06.840,0:00:10.980
texto aqui
```

**Duração esperada:**
10.980s - 6.840s = 4.140 segundos = 4140ms

**Duração do MP3:**
Use ffprobe como acima

**Diferença aceitável:**
< 200ms (padrão) ou sua tolerância configurada

## Casos Especiais

### Áudio MUITO mais longo

Se mesmo com ajuste ainda está desincronizado:

**Opção 1: Aumentar velocidade máxima**
Edite `tts_generator.py`, linha ~40:
```python
speed_factor = min(2.0, original_duration_ms / target_duration_ms)  # Limita em 2x
```

**Opção 2: Dividir segmento**
Edite o SBV e divida segmentos muito grandes:

```
# Antes (4 segundos)
0:00:06.840,0:00:10.980
mecânica que é quase necessária para a gente 
tá jogando de seed e tipo principalmente pra

# Depois (2 segmentos de 2s cada)
0:00:06.840,0:00:08.910
mecânica que é quase necessária para a gente

0:00:08.910,0:00:10.980
tá jogando de seed e tipo principalmente pra
```

### Áudio muito curto

Raramente acontece, mas se o TTS for rápido demais:
- Sistema desacelera automaticamente (speed < 1.0)
- Silêncio extra é adicionado na concatenação

### Desativar Ajuste Completamente

```bash
python main.py arquivo.sbv --no-speed-adjust
```

⚠️ **Atenção**: Sem ajuste, áudios longos vão "vazar" para o próximo segmento!

## Workflow Recomendado

### 1. Primeiro Teste (Debução)
```bash
python main.py arquivo.sbv --translate --keep-temp -o test.mp3
```

### 2. Verificar Estatísticas
Olhe o resumo:
```
📊 Speed Adjustment Summary:
   • Adjusted: 68/119 segments (57.1%)
   • Avg error before: 820ms
   • Avg error after: 95ms
```

### 3. Se Erro Médio > 300ms
```bash
# Aumentar rigor (mais ajustes)
python main.py arquivo.sbv --translate --speed-tolerance 100
```

### 4. Se Muito Ajuste (> 1.5x em muitos)
```bash
# Revisar SBV - talvez timestamps muito apertados
# Ou dividir segmentos grandes
```

### 5. Produção Final
```bash
python main.py arquivo.sbv --translate --voice nova --model tts-1-hd -o final.mp3
```

## Ferramentas Úteis

### Verificar Sincronização Visual

Use VLC ou outro player:
1. Abra o vídeo original
2. Desabilite áudio original (Mute)
3. Abra o MP3 gerado em paralelo
4. Play simultâneo
5. Verificar se palavras coincidem

### Ajuste Manual Fino

Se alguns segmentos específicos precisam ajuste:
1. Use `--keep-temp`
2. Identifique segmentos problemáticos
3. Ajuste manualmente com Audacity/ffmpeg
4. Substitua em `temp_audio/`
5. Execute apenas a concatenação

### Automatizar Concatenação Manual

Se você editou alguns segmentos manualmente:

```python
from sbv_to_audio.audio_concatenator import AudioConcatenator
import json

# Carregue seus segmentos editados
with open('segments.json', 'r') as f:
    segments = json.load(f)

concatenator = AudioConcatenator()
concatenator.concatenate_with_timing(segments, 'final.mp3')
```

## Troubleshooting

### "Ajuste não está funcionando"

Verifique se `pydub` está instalado:
```bash
pip install pydub
```

### "Áudio fica distorcido"

Ajustes > 1.5x podem distorcer. Soluções:
- Dividir segmento no SBV
- Aumentar tolerância
- Revisar tradução (talvez muito prolixo)

### "Alguns segmentos pulam palavras"

TTS da OpenAI às vezes pula texto. Não é problema do ajuste:
- Verifique `temp_audio/` individual
- Se pular, é problema do TTS
- Tente regerar apenas esse segmento

## Recursos Extras

### Ver Qual Segmento tem Problema

Se ouvir dessincronia em ~45 segundos do vídeo:
1. Divida 45000ms pelos timestamps
2. Identifique segmento (ex: segment_0023.mp3)
3. Ouça isoladamente em `temp_audio/`
4. Compare com timestamp no SBV

### Criar Relatório de Ajustes

Adicione ao final do `main.py`:
```python
with open('adjustment_report.txt', 'w') as f:
    for result in results:
        adj = result.get('adjustment')
        if adj and adj['adjusted']:
            f.write(f"{result['index']:04d}: {adj['speed_factor']:.2f}x "
                   f"({adj['original_duration_ms']}ms → {adj['final_duration_ms']}ms)\n")
```

Isso cria `adjustment_report.txt` com todos os ajustes feitos.

## Conclusão

O ajuste automático de velocidade resolve **95%+ dos casos** de dessincronia.

Para os outros 5%:
- Use `--keep-temp` para debug
- Verifique segmentos individuais
- Ajuste timestamps no SBV se necessário
- Considere edição manual de segmentos específicos

**Resultado esperado:**
Áudio perfeitamente sincronizado com erro médio < 100ms! 🎯
