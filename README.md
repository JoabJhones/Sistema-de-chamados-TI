# Sistema de Chamados TI

Um sistema de chamados para suporte de TI desenvolvido em Python com Flask e Socket.IO, permitindo comunicação em tempo real entre usuários e equipe de suporte técnico.

## Funcionalidades

- Registro e login de usuários
- Criação e gerenciamento de chamados de suporte
- Chat em tempo real para comunicação entre usuários e equipe de TI
- Diferentes níveis de acesso (usuário, suporte, administrador)
- Atribuição de chamados para técnicos específicos
- Acompanhamento de status e histórico de chamados

## Requisitos

- Python 3.8 ou superior
- Pip (gerenciador de pacotes Python)
- Navegador web moderno

## Instalação

1. Clone ou baixe este repositório

2. Navegue até a pasta do projeto
   ```
   cd caminho/para/o/projeto
   ```

3. Crie um ambiente virtual (opcional, mas recomendado)
   ```
   python -m venv venv
   ```

4. Ative o ambiente virtual
   - No Windows:
     ```
     venv\Scripts\activate
     ```
   - No Linux/Mac:
     ```
     source venv/bin/activate
     ```

5. Instale as dependências
   ```
   pip install -r requirements.txt
   ```

## Executando o Sistema

1. Inicie o servidor Flask
   ```
   python app.py
   ```

2. Acesse o sistema no navegador
   ```
   http://localhost:5000
   ```

## Usuário Administrador Padrão

O sistema cria automaticamente um usuário administrador na primeira execução:

- **Usuário**: admin
- **Senha**: admin123

> **Importante**: Altere a senha do administrador após o primeiro login por motivos de segurança.

## Estrutura do Projeto

- `app.py` - Arquivo principal da aplicação
- `templates/` - Arquivos HTML para as páginas do sistema
- `helpdesk.db` - Banco de dados SQLite (criado automaticamente)

## Níveis de Acesso

- **Usuário**: Pode criar e visualizar seus próprios chamados
- **Suporte**: Pode visualizar e responder a todos os chamados
- **Administrador**: Acesso completo, incluindo atribuição de chamados e gerenciamento de usuários

## Personalização

Para personalizar o sistema para sua organização:

1. Modifique os templates HTML na pasta `templates/`
2. Ajuste as configurações no arquivo `app.py`
3. Adicione funcionalidades específicas conforme necessário

## Segurança

Este sistema utiliza:

- Senhas armazenadas com hash seguro
- Proteção de rotas com verificação de sessão
- Validação de formulários

## Licença

Este projeto é disponibilizado como código aberto sob a licença MIT.