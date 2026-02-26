#!/bin/bash
# Script de DEBUG - Manter arquivos temporários para inspeção

echo "===================================="
echo "SBV to Audio - DEBUG Mode"
echo "Arquivos temporários serão mantidos"
echo "===================================="
echo ""

# Verificar se o arquivo .env existe
if [ ! -f .env ]; then
    echo "ERRO: Arquivo .env não encontrado!"
    echo ""
    echo "Por favor, crie o arquivo .env com sua chave da OpenAI:"
    echo "1. Copie o arquivo .env.example para .env"
    echo "2. Edite .env e adicione sua chave: OPENAI_API_KEY=sk-..."
    echo ""
    exit 1
fi

# Processar com --keep-temp e --translate
echo "Processando: captions/setups-and-delay-captions.sbv"
echo "Modo: DEBUG (arquivos temp serão mantidos)"
echo "Tradução: PT-BR -> EN"
echo "Ajuste de velocidade: ATIVO"
echo ""

python main.py "captions/setups-and-delay-captions.sbv" \
    --translate \
    --voice nova \
    --keep-temp \
    -o "output/debug-audio.mp3"

echo ""
echo "===================================="
echo "Debug concluído!"
echo "===================================="
echo ""
echo "Áudio final: output/debug-audio.mp3"
echo "Arquivos temp: temp_audio/segment_XXXX.mp3"
echo ""
echo "Você pode:"
echo "  - Ouvir cada segmento individual em temp_audio/"
echo "  - Verificar duração dos arquivos MP3"
echo "  - Comparar com os timestamps do SBV"
echo ""
