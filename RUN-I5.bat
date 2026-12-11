@echo off
setlocal EnableExtensions EnableDelayedExpansion

title AGN - Executor automatico de testes I5

cd /d "%~dp0"

echo.
echo ============================================================
echo  AUTONOMOUS GENESIS NETWORK - VALIDACAO AUTOMATICA I5
echo ============================================================
echo.

if not exist ".git" (
    echo [ERRO] Este arquivo precisa ficar na raiz do repositorio AGN.
    pause
    exit /b 1
)

where git >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Git nao foi encontrado no PATH.
    pause
    exit /b 1
)

for /f "delims=" %%B in ('git branch --show-current 2^>nul') do set "CURRENT_BRANCH=%%B"
if not "!CURRENT_BRANCH!"=="mvp/local-prototype" (
    echo [BLOQUEADO] Branch atual: !CURRENT_BRANCH!
    echo Este executor so opera na branch mvp/local-prototype.
    pause
    exit /b 1
)

for /f "delims=" %%A in ('git status --porcelain 2^>nul') do (
    echo [BLOQUEADO] Existem alteracoes locais nao commitadas:
    git status --short
    echo.
    echo Preserve essas alteracoes antes de atualizar o repositorio.
    pause
    exit /b 1
)

where py >nul 2>&1
if errorlevel 1 (
    echo [ERRO] O Python Launcher (py) nao foi encontrado.
    pause
    exit /b 1
)

py -3.14 --version
if errorlevel 1 (
    echo [ERRO] Python 3.14 nao esta disponivel.
    pause
    exit /b 1
)

echo.
echo [1/2] Atualizando a branch autorizada...
git pull --ff-only origin mvp/local-prototype
if errorlevel 1 (
    echo.
    echo [ERRO] Atualizacao interrompida. Nenhum teste foi iniciado.
    pause
    exit /b 1
)

set "LOG=%TEMP%\AGN-I5-!RANDOM!-!RANDOM!.log"

echo.
echo [2/2] Executando a suite integrada I5...
echo O resultado completo sera salvo em:
echo !LOG!
echo.

py -3.14 -m unittest discover -s tests -v > "!LOG!" 2>&1
set "TEST_EXIT=!ERRORLEVEL!"

echo ---------------- RESULTADO DOS TESTES ----------------
type "!LOG!"
echo ------------------------------------------------------

if "!TEST_EXIT!"=="0" (
    echo.
    echo [SUCESSO] O comando de testes terminou sem falhas.
    echo Confira acima a quantidade de testes aprovados e ignorados.
) else (
    echo.
    echo [FALHA] Os testes retornaram codigo !TEST_EXIT!.
    echo Envie o conteudo do relatorio para diagnostico:
    echo !LOG!
)

echo.
echo Relatorio preservado em: !LOG!
pause
exit /b !TEST_EXIT!
