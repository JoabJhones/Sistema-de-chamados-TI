from flask import Blueprint, jsonify, request, session
import sqlite3
from datetime import datetime

# Criar um Blueprint para as rotas da API
api = Blueprint('api', __name__)

# Função auxiliar para conectar ao banco de dados
def get_db_connection():
    conn = sqlite3.connect('helpdesk.db')
    conn.row_factory = sqlite3.Row
    return conn

# Rota para obter mensagens de um chamado
@api.route('/messages/<int:ticket_id>', methods=['GET'])
def get_messages(ticket_id):
    # Verificar se o usuário está logado
    if 'user_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    conn = get_db_connection()
    
    # Verificar se o usuário tem acesso ao chamado
    user_id = session['user_id']
    user_role = session['role']
    
    # Administradores e suporte têm acesso a todos os chamados
    if user_role not in ['admin', 'support']:
        # Verificar se o chamado pertence ao usuário
        ticket = conn.execute('SELECT * FROM tickets WHERE id = ? AND user_id = ?', 
                             (ticket_id, user_id)).fetchone()
        if not ticket:
            conn.close()
            return jsonify({'error': 'Acesso negado'}), 403
    
    # Obter todas as mensagens do chamado
    messages_query = '''
    SELECT m.id, m.content, m.created_at, u.username 
    FROM messages m 
    JOIN users u ON m.user_id = u.id 
    WHERE m.ticket_id = ? 
    ORDER BY m.created_at ASC
    '''
    
    messages = conn.execute(messages_query, (ticket_id,)).fetchall()
    
    # Converter para lista de dicionários
    messages_list = []
    for message in messages:
        messages_list.append({
            'id': message['id'],
            'content': message['content'],
            'created_at': message['created_at'],
            'username': message['username']
        })
    
    conn.close()
    
    return jsonify({'messages': messages_list})

# Rota para obter estatísticas dos chamados (para o dashboard)
@api.route('/statistics', methods=['GET'])
def get_statistics():
    # Verificar se o usuário está logado
    if 'user_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    # Apenas administradores e suporte podem ver estatísticas gerais
    user_role = session['role']
    user_id = session['user_id']
    
    conn = get_db_connection()
    
    # Estatísticas diferentes com base no papel do usuário
    if user_role in ['admin', 'support']:
        # Total de chamados
        total = conn.execute('SELECT COUNT(*) as count FROM tickets').fetchone()['count']
        
        # Chamados por status
        open_tickets = conn.execute("SELECT COUNT(*) as count FROM tickets WHERE status = 'Aberto'").fetchone()['count']
        in_progress = conn.execute("SELECT COUNT(*) as count FROM tickets WHERE status = 'Em Andamento'").fetchone()['count']
        resolved = conn.execute("SELECT COUNT(*) as count FROM tickets WHERE status = 'Resolvido'").fetchone()['count']
        closed = conn.execute("SELECT COUNT(*) as count FROM tickets WHERE status = 'Fechado'").fetchone()['count']
        
        # Chamados por prioridade
        low = conn.execute("SELECT COUNT(*) as count FROM tickets WHERE priority = 'Baixa'").fetchone()['count']
        medium = conn.execute("SELECT COUNT(*) as count FROM tickets WHERE priority = 'Média'").fetchone()['count']
        high = conn.execute("SELECT COUNT(*) as count FROM tickets WHERE priority = 'Alta'").fetchone()['count']
        critical = conn.execute("SELECT COUNT(*) as count FROM tickets WHERE priority = 'Crítica'").fetchone()['count']
        
        # Chamados atribuídos ao usuário (para suporte)
        if user_role == 'support':
            assigned = conn.execute('SELECT COUNT(*) as count FROM tickets WHERE assigned_to = ?', 
                                 (user_id,)).fetchone()['count']
        else:
            assigned = 0
        
        # Dados para o gráfico
        chart_data = {
            'open': open_tickets,
            'in_progress': in_progress,
            'resolved': resolved,
            'closed': closed
        }
        
        # Prioridades para o gráfico
        priority_data = {
            'low': low,
            'medium': medium,
            'high': high,
            'critical': critical
        }
        
    else:  # Usuário comum
        # Total de chamados do usuário
        total = conn.execute('SELECT COUNT(*) as count FROM tickets WHERE user_id = ?', 
                           (user_id,)).fetchone()['count']
        
        # Chamados por status do usuário
        open_tickets = conn.execute("SELECT COUNT(*) as count FROM tickets WHERE user_id = ? AND status = 'Aberto'", 
                                  (user_id,)).fetchone()['count']
        in_progress = conn.execute("SELECT COUNT(*) as count FROM tickets WHERE user_id = ? AND status = 'Em Andamento'", 
                                 (user_id,)).fetchone()['count']
        resolved = conn.execute("SELECT COUNT(*) as count FROM tickets WHERE user_id = ? AND status = 'Resolvido'", 
                              (user_id,)).fetchone()['count']
        closed = conn.execute("SELECT COUNT(*) as count FROM tickets WHERE user_id = ? AND status = 'Fechado'", 
                            (user_id,)).fetchone()['count']
        
        # Dados para o gráfico
        chart_data = {
            'open': open_tickets,
            'in_progress': in_progress,
            'resolved': resolved,
            'closed': closed
        }
        
        # Não há dados de prioridade para usuários comuns
        priority_data = {}
        assigned = 0
    
    conn.close()
    
    return jsonify({
        'total': total,
        'open': open_tickets,
        'in_progress': in_progress,
        'resolved': resolved,
        'closed': closed,
        'assigned': assigned,
        'chart_data': chart_data,
        'priority_data': priority_data
    })

# Rota para obter a lista de técnicos (para atribuição de chamados)
@api.route('/technicians', methods=['GET'])
def get_technicians():
    # Verificar se o usuário está logado e é admin
    if 'user_id' not in session or session['role'] != 'admin':
        return jsonify({'error': 'Não autorizado'}), 401
    
    conn = get_db_connection()
    
    # Obter todos os usuários com papel de suporte ou admin
    technicians = conn.execute(
        "SELECT id, username FROM users WHERE role IN ('support', 'admin')"
    ).fetchall()
    
    # Converter para lista de dicionários
    technicians_list = []
    for tech in technicians:
        technicians_list.append({
            'id': tech['id'],
            'username': tech['username']
        })
    
    conn.close()
    
    return jsonify({'technicians': technicians_list})

# Rota para obter informações de um usuário
@api.route('/user/<int:user_id>', methods=['GET'])
def get_user(user_id):
    # Verificar se o usuário está logado
    if 'user_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    # Apenas administradores podem ver detalhes de qualquer usuário
    # Outros usuários só podem ver seus próprios detalhes
    if session['role'] != 'admin' and session['user_id'] != user_id:
        return jsonify({'error': 'Acesso negado'}), 403
    
    conn = get_db_connection()
    
    # Obter informações do usuário
    user = conn.execute('SELECT id, username, email, role, created_at FROM users WHERE id = ?', 
                       (user_id,)).fetchone()
    
    if not user:
        conn.close()
        return jsonify({'error': 'Usuário não encontrado'}), 404
    
    # Converter para dicionário
    user_data = {
        'id': user['id'],
        'username': user['username'],
        'email': user['email'],
        'role': user['role'],
        'created_at': user['created_at']
    }
    
    conn.close()
    
    return jsonify({'user': user_data})

# Rota para obter informações de um chamado
@api.route('/ticket/<int:ticket_id>', methods=['GET'])
def get_ticket(ticket_id):
    # Verificar se o usuário está logado
    if 'user_id' not in session:
        return jsonify({'error': 'Não autorizado'}), 401
    
    conn = get_db_connection()
    
    # Verificar se o usuário tem acesso ao chamado
    user_id = session['user_id']
    user_role = session['role']
    
    # Administradores e suporte têm acesso a todos os chamados
    if user_role not in ['admin', 'support']:
        # Verificar se o chamado pertence ao usuário
        ticket = conn.execute('SELECT * FROM tickets WHERE id = ? AND user_id = ?', 
                             (ticket_id, user_id)).fetchone()
        if not ticket:
            conn.close()
            return jsonify({'error': 'Acesso negado'}), 403
    
    # Obter informações do chamado com nome do criador e do técnico atribuído
    ticket_query = '''
    SELECT t.*, 
           u1.username as creator_name,
           u2.username as assigned_name
    FROM tickets t
    JOIN users u1 ON t.user_id = u1.id
    LEFT JOIN users u2 ON t.assigned_to = u2.id
    WHERE t.id = ?
    '''
    
    ticket = conn.execute(ticket_query, (ticket_id,)).fetchone()
    
    if not ticket:
        conn.close()
        return jsonify({'error': 'Chamado não encontrado'}), 404
    
    # Converter para dicionário
    ticket_data = {
        'id': ticket['id'],
        'title': ticket['title'],
        'description': ticket['description'],
        'status': ticket['status'],
        'priority': ticket['priority'],
        'user_id': ticket['user_id'],
        'creator_name': ticket['creator_name'],
        'assigned_to': ticket['assigned_to'],
        'assigned_name': ticket['assigned_name'],
        'created_at': ticket['created_at'],
        'updated_at': ticket['updated_at']
    }
    
    conn.close()
    
    return jsonify({'ticket': ticket_data})