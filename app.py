import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_socketio import SocketIO, emit, join_room, leave_room
from werkzeug.security import generate_password_hash, check_password_hash
from api import api

app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24).hex()
socketio = SocketIO(app, cors_allowed_origins="*")

# Registrar o blueprint da API
app.register_blueprint(api, url_prefix='/api')

# Adicionar função now() ao contexto do template
@app.context_processor
def inject_now():
    return {'now': datetime.now}

# Configuração do banco de dados
def get_db_connection():
    conn = sqlite3.connect('helpdesk.db')
    conn.row_factory = sqlite3.Row
    return conn

# Inicialização do banco de dados
def init_db():
    conn = get_db_connection()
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
    
    # Criar usuário admin padrão se não existir
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    admin = cursor.fetchone()
    if not admin:
        cursor.execute(
            "INSERT INTO users (username, password, email, role) VALUES (?, ?, ?, ?)",
            ('admin', generate_password_hash('admin123'), 'admin@helpdesk.com', 'admin')
        )
    
    conn.commit()
    conn.close()

# Inicializar o banco de dados
init_db()

# Rotas da aplicação
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('dashboard'))
        
        flash('Credenciais inválidas. Tente novamente.')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']
        
        conn = get_db_connection()
        
        # Verificar se o usuário já existe
        existing_user = conn.execute('SELECT * FROM users WHERE username = ? OR email = ?', 
                                    (username, email)).fetchone()
        
        if existing_user:
            conn.close()
            flash('Nome de usuário ou email já existe.')
            return render_template('register.html')
        
        # Criar novo usuário (papel padrão é 'user')
        conn.execute(
            'INSERT INTO users (username, password, email, role) VALUES (?, ?, ?, ?)',
            (username, generate_password_hash(password), email, 'user')
        )
        conn.commit()
        conn.close()
        
        flash('Registro concluído com sucesso! Faça login para continuar.')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    
    if session['role'] == 'admin' or session['role'] == 'support':
        # Para admin e suporte, mostrar todos os chamados
        tickets = conn.execute(
            '''SELECT t.*, u.username as creator_name 
               FROM tickets t 
               JOIN users u ON t.user_id = u.id 
               ORDER BY 
                  CASE 
                    WHEN t.status = 'Aberto' THEN 1 
                    WHEN t.status = 'Em Andamento' THEN 2 
                    ELSE 3 
                  END, 
                  CASE 
                    WHEN t.priority = 'Alta' THEN 1 
                    WHEN t.priority = 'Média' THEN 2 
                    ELSE 3 
                  END, 
                  t.created_at DESC'''
        ).fetchall()
    else:
        # Para usuários normais, mostrar apenas seus próprios chamados
        tickets = conn.execute(
            '''SELECT t.*, u.username as creator_name 
               FROM tickets t 
               JOIN users u ON t.user_id = u.id 
               WHERE t.user_id = ? 
               ORDER BY t.created_at DESC''', 
            (session['user_id'],)
        ).fetchall()
    
    conn.close()
    
    return render_template('dashboard.html', tickets=tickets)

@app.route('/ticket/new', methods=['GET', 'POST'])
def new_ticket():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        priority = request.form['priority']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            'INSERT INTO tickets (title, description, status, priority, user_id) VALUES (?, ?, ?, ?, ?)',
            (title, description, 'Aberto', priority, session['user_id'])
        )
        
        ticket_id = cursor.lastrowid
        
        # Adicionar mensagem inicial ao chamado
        cursor.execute(
            'INSERT INTO messages (ticket_id, user_id, content) VALUES (?, ?, ?)',
            (ticket_id, session['user_id'], f"Chamado criado: {description}")
        )
        
        conn.commit()
        conn.close()
        
        # Emitir evento de novo chamado via Socket.IO
        socketio.emit('new_ticket', {
            'id': ticket_id,
            'title': title,
            'description': description,
            'creator': session['username']
        })
        
        flash('Chamado criado com sucesso!')
        return redirect(url_for('view_ticket', ticket_id=ticket_id))
    
    return render_template('new_ticket.html')

@app.route('/ticket/<int:ticket_id>')
def view_ticket(ticket_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    
    # Obter informações do chamado
    ticket = conn.execute(
        '''SELECT t.*, u.username as creator_name, 
           a.username as assigned_name 
           FROM tickets t 
           JOIN users u ON t.user_id = u.id 
           LEFT JOIN users a ON t.assigned_to = a.id 
           WHERE t.id = ?''', 
        (ticket_id,)
    ).fetchone()
    
    if not ticket:
        conn.close()
        flash('Chamado não encontrado.')
        return redirect(url_for('dashboard'))
    
    # Verificar permissão (apenas o criador, admin ou suporte podem ver)
    if ticket['user_id'] != session['user_id'] and session['role'] not in ['admin', 'support']:
        conn.close()
        flash('Você não tem permissão para ver este chamado.')
        return redirect(url_for('dashboard'))
    
    # Obter mensagens do chamado
    messages = conn.execute(
        '''SELECT m.*, u.username 
           FROM messages m 
           JOIN users u ON m.user_id = u.id 
           WHERE m.ticket_id = ? 
           ORDER BY m.created_at ASC''', 
        (ticket_id,)
    ).fetchall()
    
    # Obter lista de técnicos para atribuição
    support_staff = None
    if session['role'] == 'admin':
        support_staff = conn.execute(
            "SELECT id, username FROM users WHERE role IN ('admin', 'support')"
        ).fetchall()
    
    conn.close()
    
    return render_template('view_ticket.html', ticket=ticket, messages=messages, support_staff=support_staff)

@app.route('/ticket/<int:ticket_id>/update', methods=['POST'])
def update_ticket(ticket_id):
    if 'user_id' not in session or session['role'] not in ['admin', 'support']:
        return redirect(url_for('login'))
    
    status = request.form.get('status')
    assigned_to = request.form.get('assigned_to')
    
    conn = get_db_connection()
    
    # Atualizar status e atribuição
    if status and assigned_to:
        conn.execute(
            'UPDATE tickets SET status = ?, assigned_to = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
            (status, assigned_to, ticket_id)
        )
    elif status:
        conn.execute(
            'UPDATE tickets SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
            (status, ticket_id)
        )
    elif assigned_to:
        conn.execute(
            'UPDATE tickets SET assigned_to = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
            (assigned_to, ticket_id)
        )
    
    # Adicionar mensagem sobre a atualização
    update_message = "Chamado atualizado: "
    if status:
        update_message += f"Status alterado para {status}. "
    
    if assigned_to:
        assigned_user = conn.execute('SELECT username FROM users WHERE id = ?', (assigned_to,)).fetchone()
        if assigned_user:
            update_message += f"Atribuído para {assigned_user['username']}."
    
    conn.execute(
        'INSERT INTO messages (ticket_id, user_id, content) VALUES (?, ?, ?)',
        (ticket_id, session['user_id'], update_message)
    )
    
    conn.commit()
    conn.close()
    
    return redirect(url_for('view_ticket', ticket_id=ticket_id))

# Socket.IO para chat em tempo real
@socketio.on('join')
def on_join(data):
    if 'user_id' not in session:
        return
    
    room = data['ticket_id']
    join_room(room)
    
    # Notificar que um usuário entrou no chat
    emit('status', {'msg': f"{session['username']} entrou no chat"}, room=room)

@socketio.on('leave')
def on_leave(data):
    if 'user_id' not in session:
        return
    
    room = data['ticket_id']
    leave_room(room)
    
    # Notificar que um usuário saiu do chat
    emit('status', {'msg': f"{session['username']} saiu do chat"}, room=room)

@socketio.on('message')
def on_message(data):
    if 'user_id' not in session:
        return
    
    ticket_id = data['ticket_id']
    message = data['message']
    
    # Salvar mensagem no banco de dados
    conn = get_db_connection()
    conn.execute(
        'INSERT INTO messages (ticket_id, user_id, content) VALUES (?, ?, ?)',
        (ticket_id, session['user_id'], message)
    )
    conn.commit()
    
    # Obter informações do usuário para exibição
    user = conn.execute('SELECT username FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    conn.close()
    
    # Enviar mensagem para todos no chat
    emit('message', {
        'username': user['username'],
        'content': message,
        'ticket_id': ticket_id,
        'created_at': datetime.now().isoformat()
    }, room=ticket_id)

# Nota: A rota de API para obter mensagens foi movida para o arquivo api.py

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0')