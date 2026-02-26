@echo off
REM Script de DEBUG - Manter arquivos temporarios para inspecao

echo ====================================
echo SBV to Audio - DEBUG Mode
echo Arquivos temporarios serao mantidos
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

REM Processar com --keep-temp e --translate
echo Processando: captions\setups-and-delay-captions.sbv
echo Modo: DEBUG (arquivos temp serao mantidos)
echo Traducao: PT-BR -^> EN
echo Ajuste de velocidade: ATIVO
echo.

python main.py "captions\setups-and-delay-captions.sbv" ^
    --translate ^
    --voice nova ^
    --keep-temp ^
    -o "output\debug-audio.mp3"

echo.
echo ====================================
echo Debug concluido!
echo ====================================
echo.
echo Audio final: output\debug-audio.mp3
echo Arquivos temp: temp_audio\segment_XXXX.mp3
echo.
echo Voce pode:
echo  - Ouvir cada segmento individual em temp_audio\
echo  - Verificar duracao dos arquivos MP3
echo  - Comparar com os timestamps do SBV
echo.
pause
