#!/bin/bash

echo "======================================================"
echo "   Sistema de Chamados TI - Iniciando Servidor"
echo "======================================================"
echo 

# Verificar se o Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "ERRO: Python3 não encontrado. Por favor, instale o Python 3.8 ou superior."
    echo "Você pode baixar o Python em: https://www.python.org/downloads/"
    exit 1
fi

echo "Verificando ambiente virtual..."

# Verificar se o ambiente virtual existe
if [ ! -d "venv" ]; then
    echo "Criando ambiente virtual..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "ERRO: Falha ao criar ambiente virtual."
        exit 1
    fi
fi

echo "Ativando ambiente virtual..."
source venv/bin/activate

echo "Instalando dependências..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERRO: Falha ao instalar dependências."
    exit 1
fi

echo "Inicializando banco de dados..."
python init_db.py

echo 
echo "======================================================"
echo "   Sistema de Chamados TI - Servidor Iniciado"
echo "======================================================"
echo 
echo "Acesse http://localhost:5000 no seu navegador"
echo 
echo "Usuários padrão:"
echo " - Admin: usuário=admin, senha=admin123"
echo " - Suporte: usuário=suporte, senha=suporte123"
echo " - Usuário: usuário=usuario, senha=usuario123"
echo 
echo "Pressione Ctrl+C para encerrar o servidor"
echo "======================================================"
echo 

python run.py