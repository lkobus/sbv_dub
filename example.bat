@echo off
REM Script de exemplo para processar arquivo SBV

echo ====================================
echo SBV to Audio Converter - Exemplo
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

REM Processar o arquivo de exemplo
echo Processando: captions\setups-and-delay-captions.sbv
echo.

python main.py "captions\setups-and-delay-captions.sbv" -o "output\setups-and-delay.mp3" --voice onyx

echo.
echo ====================================
echo Processamento concluido!
echo ====================================
pause
