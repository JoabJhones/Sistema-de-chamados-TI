import sqlite3
from werkzeug.security import generate_password_hash

# Função para inicializar o banco de dados
def init_db():
    print("Inicializando banco de dados...")
    conn = sqlite3.connect('helpdesk.db')
    cursor = conn.cursor()
    
    # Tabela de usuários
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        role TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Tabela de chamados
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        status TEXT NOT NULL,
        priority TEXT NOT NULL,
        user_id INTEGER NOT NULL,
        assigned_to INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (assigned_to) REFERENCES users (id)
    )
    ''')
    
    # Tabela de mensagens
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ticket_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (ticket_id) REFERENCES tickets (id),
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    # Criar usuários padrão
    create_default_users(cursor)
    
    conn.commit()
    conn.close()
    print("Banco de dados inicializado com sucesso!")

# Função para criar usuários padrão
def create_default_users(cursor):
    # Verificar se o usuário admin já existe
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    admin = cursor.fetchone()
    if not admin:
        print("Criando usuário administrador padrão...")
        cursor.execute(
            "INSERT INTO users (username, password, email, role) VALUES (?, ?, ?, ?)",
            ('admin', generate_password_hash('admin123'), 'admin@helpdesk.com', 'admin')
        )
    
    # Verificar se o usuário de suporte já existe
    cursor.execute("SELECT * FROM users WHERE username = 'suporte'")
    support = cursor.fetchone()
    if not support:
        print("Criando usuário de suporte padrão...")
        cursor.execute(
            "INSERT INTO users (username, password, email, role) VALUES (?, ?, ?, ?)",
            ('suporte', generate_password_hash('suporte123'), 'suporte@helpdesk.com', 'support')
        )
    
    # Verificar se o usuário comum já existe
    cursor.execute("SELECT * FROM users WHERE username = 'usuario'")
    user = cursor.fetchone()
    if not user:
        print("Criando usuário comum padrão...")
        cursor.execute(
            "INSERT INTO users (username, password, email, role) VALUES (?, ?, ?, ?)",
            ('usuario', generate_password_hash('usuario123'), 'usuario@exemplo.com', 'user')
        )

# Executar a inicialização
if __name__ == "__main__":
    init_db()
    print("\nUsuários padrão criados:")
    print("1. Administrador")
    print("   - Usuário: admin")
    print("   - Senha: admin123")
    print("2. Suporte")
    print("   - Usuário: suporte")
    print("   - Senha: suporte123")
    print("3. Usuário comum")
    print("   - Usuário: usuario")
    print("   - Senha: usuario123")
    print("\nExecute 'python app.py' para iniciar o sistema.")