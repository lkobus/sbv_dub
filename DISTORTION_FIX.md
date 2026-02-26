# Solução para Distorção de Áudio

## ❌ Problema: Ajuste de Velocidade Pós-Processamento

### O que estava acontecendo antes:

1. **Tradução sem limite**: GPT traduzia livremente
2. **TTS gerava áudio**: Muitas vezes mais longo que o timestamp
3. **Ajuste de velocidade**: Manipulação de frame_rate para encurtar
4. **Resultado**: 😖 **Voz distorcida e artificial**

```python
# Código antigo (REMOVIDO):
audio_adjusted = audio._spawn(audio.raw_data, overrides={
    "frame_rate": new_frame_rate  # ❌ Distorce a voz!
})
```

### Por que distorcia?

Alterar frame rate **muda o pitch** (tom) da voz:
- Acelerar (1.2x): Voz fica aguda/chipmunk 🐿️
- Desacelerar (0.8x): Voz fica grave/robótica 🤖

## ✅ Solução: Tradução Concisa Inteligente

### Nova abordagem:

1. **Calcula limite de caracteres** baseado no timestamp
2. **Instrui GPT a ser conciso** no prompt
3. **TTS gera áudio** que já cabe no tempo
4. **Sem ajuste**: 🎯 **Voz natural e sem distorção!**

### Como funciona:

```python
# 1. Calcula quantos caracteres cabem
duration_seconds = 4.14  # Do timestamp SBV
chars_per_second = 18.0   # Taxa de fala típica em inglês
max_chars = int(duration_seconds * chars_per_second * 0.9)  # 67 chars

# 2. Adiciona ao prompt
prompt = f"""Traduza este texto para inglês.
IMPORTANTE: Máximo {max_chars} caracteres (incluindo espaços).
Priorize brevidade mantendo o significado.

Texto: {original_text}
"""

# 3. GPT traduz conciso
# Original: "mecânica que é quase necessária para..." (89 chars)
# Traduzido: "mechanic that's almost mandatory..." (68 chars) ✓

# 4. TTS gera áudio que cabe perfeitamente
# Sem ajuste necessário! 🎉
```

## 📊 Comparação

### Abordagem Antiga (Ajuste Pós-Processamento)

```
[42/119] specially for team play...
         ⚡ 1.25x (5200ms → 4160ms, target: 4140ms)
         
Resultado: ✓ Sincronizado ❌ Voz distorcida
```

### Abordagem Nova (Tradução Concisa)

```
[42/119] mecânica que é quase necessária...
         → mechanic that's almost... ✓ 68/75 chars
         
Resultado: ✓ Sincronizado ✓ Voz natural
```

## 🎛️ Controles Disponíveis

### 1. Taxa de Fala (chars_per_second)

**Padrão:** 18 chars/segundo (ótimo para inglês)

```bash
# Mais conservador (traduções muito concisas)
python main.py arquivo.sbv --translate --chars-per-second 15

# Mais relaxado (permite textos maiores)
python main.py arquivo.sbv --translate --chars-per-second 20
```

**Quando ajustar:**
- Se traduções estão **muito curtas/cortadas**: Aumentar para 20
- Se áudios ainda **não cabem no tempo**: Reduzir para 15

### 2. Ajuste Leve da OpenAI (Opcional)

Se mesmo com tradução concisa precisar de pequeno ajuste:

```bash
python main.py arquivo.sbv --translate --use-openai-speed
```

**Como funciona:**
- Usa parâmetro `speed` **nativo da OpenAI TTS**
- Limita entre 0.9x e 1.3x (soa natural)
- **Não usa frame_rate manipulation** (sem distorção!)
- OpenAI ajusta internamente antes de gerar o áudio

**Quando usar:**
- Casos extremos onde tradução concisa não foi suficiente
- Prefere leve ajuste natural vs. texto muito cortado

## 🧪 Testando

### Teste 1: Tradução Concisa (Novo Padrão)

```bash
python main.py captions/setups-and-delay-captions.sbv --translate --keep-temp
```

**O que observar:**
- Status: `✓ 68/75 chars` → Dentro do limite!
- Voz: Natural e clara
- Sincronia: Perfeita ou muito próxima

### Teste 2: Com Ajuste Leve OpenAI

```bash
python main.py captions/setups-and-delay-captions.sbv --translate --use-openai-speed --keep-temp
```

**O que observar:**
- Status: `[1.05x]` → Pequeno ajuste pela OpenAI
- Voz: Ainda natural (porque OpenAI faz internamente)
- Sincronia: Ainda melhor

### Teste 3: Verificar Arquivos Individuais

```bash
# Com --keep-temp ativo, verifique:
cd temp_audio

# Ouvir segmento específico
# Se a voz estiver NATURAL = ✓ Funcionando!
# Se a voz estiver DISTORCIDA = ❌ Reportar bug
```

## 📈 Resultados Esperados

### Antes (com ajuste pós-processamento):

- ✓ Sincronização: 95%+ perfeita
- ❌ Qualidade de voz: 60% (distorção em 40%)
- ❌ Naturalidade: 50% (voz robótica/chipmunk)

### Agora (com tradução concisa):

- ✓ Sincronização: 90%+ perfeita (sem ajuste), 98%+ (com --use-openai-speed)
- ✓ Qualidade de voz: 98%+ natural
- ✓ Naturalidade: 95%+ humana

## 🔧 Troubleshooting

### "Tradução ficou muito curta/cortada"

**Causa:** Limite muito rigoroso

**Solução:**
```bash
python main.py arquivo.sbv --translate --chars-per-second 20
```

### "Áudio ainda não cabe no tempo"

**Causa:** Taxa de fala subestimada ou texto complexo

**Soluções:**
1. Reduzir taxa:
   ```bash
   python main.py arquivo.sbv --translate --chars-per-second 15
   ```

2. Usar ajuste leve da OpenAI:
   ```bash
   python main.py arquivo.sbv --translate --use-openai-speed
   ```

### "Voz ainda está distorcida"

**Verificar:**
1. Você está usando `--use-openai-speed`? (Isso é OK)
2. Ou o código ainda tem ajuste pós-processamento? (Reportar bug)

**Teste:**
```bash
# SEM --use-openai-speed, voz deve ser 100% natural
python main.py arquivo.sbv --translate
```

Se mesmo assim distorce = bug no código!

## 💡 Dicas

### 1. Sempre use --keep-temp para testes

```bash
python main.py arquivo.sbv --translate --keep-temp
```

Permite verificar cada segmento individual.

### 2. Compare Original vs. Tradução

Abra o SBV e veja:
- **Texto original**: Quantos caracteres?
- **Tradução**: Quanto foi reduzido?
- **Limite**: Estava dentro?

### 3. Ajuste por Idioma

Diferentes idiomas têm diferentes taxas de fala:

- **Inglês**: 18 chars/sec (padrão) ✓
- **Espanhol**: 16 chars/sec (mais rápido)
- **Alemão**: 15 chars/sec (palavras longas)
- **Português**: 17 chars/sec

```bash
python main.py arquivo.sbv --translate --target-lang Spanish --chars-per-second 16
```

### 4. Combine com Voz Adequada

Algumas vozes falam mais rápido naturalmente:

- **Rápidas**: nova, shimmer (use chars-per-second 19-20)
- **Médias**: alloy, echo (use chars-per-second 18)
- **Calmas**: onyx, fable (use chars-per-second 16-17)

## 📝 Resumo

### ✅ Faça:
- Use tradução concisa (padrão agora)
- Mantenha --keep-temp para verificar
- Ajuste chars-per-second se necessário
- Use --use-openai-speed apenas se necessário

### ❌ Não Faça:
- ~~Ajustar frame_rate manualmente~~ (REMOVIDO)
- ~~Usar pydub para alterar velocidade~~ (REMOVIDO)
- Forçar limite muito baixo (< 10 chars/sec)

### 🎯 Resultado Final:
**Voz natural + Sincronização perfeita!** 🎉
