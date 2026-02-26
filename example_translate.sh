#!/bin/bash
# Script de exemplo para processar arquivo SBV com TRADUÇÃO

echo "===================================="
echo "SBV to Audio - Exemplo com Tradução"
echo "PT-BR para EN"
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

# Processar o arquivo de exemplo COM TRADUÇÃO
echo "Processando: captions/setups-and-delay-captions.sbv"
echo "Tradução: PT-BR -> EN"
echo "Voz: nova (feminina)"
echo ""

python main.py "captions/setups-and-delay-captions.sbv" \
    --translate \
    --voice nova \
    -o "output/setups-and-delay-EN.mp3"

echo ""
echo "===================================="
echo "Processamento concluído!"
echo "===================================="
echo "Áudio salvo em: output/setups-and-delay-EN.mp3"
