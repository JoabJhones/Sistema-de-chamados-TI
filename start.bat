@echo off
echo ======================================================
echo    Sistema de Chamados TI - Iniciando Servidor
echo ======================================================
echo.

REM Verificar se o Python está instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERRO: Python nao encontrado. Por favor, instale o Python 3.8 ou superior.
    echo Voce pode baixar o Python em: https://www.python.org/downloads/
    pause
    exit /b
)

echo Verificando ambiente virtual...

REM Verificar se o ambiente virtual existe
if not exist venv (
    echo Criando ambiente virtual...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo ERRO: Falha ao criar ambiente virtual.
        pause
        exit /b
    )
)

echo Ativando ambiente virtual...
call venv\Scripts\activate

echo Instalando dependencias...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERRO: Falha ao instalar dependencias.
    pause
    exit /b
)

echo Inicializando banco de dados...
python init_db.py

echo.
echo ======================================================
echo    Sistema de Chamados TI - Servidor Iniciado
echo ======================================================
echo.
echo Acesse http://localhost:5000 no seu navegador
echo.
echo Usuarios padrao:
echo  - Admin: usuario=admin, senha=admin123
echo  - Suporte: usuario=suporte, senha=suporte123
echo  - Usuario: usuario=usuario, senha=usuario123
echo.
echo Pressione Ctrl+C para encerrar o servidor
echo ======================================================
echo.

python run.py

pause