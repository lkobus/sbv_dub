@echo off
REM Script de exemplo para processar arquivo SBV com TRADUCAO

echo ====================================
echo SBV to Audio - Traducao Inteligente
echo PT-BR para EN (Traducao Concisa)
echo ====================================
echo.

REM Verificar se o arquivo .env existe
if not exist .env (
    echo ERRO: Arquivo .env nao encontrado!
    echo.
    echo Por favor, crie o arquivo .env com sua chave da OpenAI:
    echo 1. Copie o arquivo .env.example para .env
    echo 2. Edite .env e adicione sua chave: OPENAI_API_KEY=sk-...
    echo.
    pause
    exit /b 1
)

REM Processar o arquivo de exemplo COM TRADUCAO CONCISA
echo Processando: captions\setups-and-delay-captions.sbv
echo.
echo Recurso: Traducao Concisa
echo - GPT traduz respeitando limites de tempo
echo - Audio TTS cabe perfeitamente sem distorcao!
echo.
echo Traducao: PT-BR -^> EN
echo Voz: nova (feminina)
echo Taxa de fala: 18 chars/segundo
echo.

python main.py "captions\setups-and-delay-captions.sbv" ^
    --translate ^
    --voice nova ^
    --keep-temp ^
    -o "output\setups-and-delay-EN.mp3"

echo.
echo ====================================
echo Processamento concluido!
echo ====================================
echo Audio salvo em: output\setups-and-delay-EN.mp3
echo Arquivos temp: temp_audio\ (para inspecao)
pause
