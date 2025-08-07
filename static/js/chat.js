// Configuração do Socket.IO
let socket;

// Inicializar o chat quando a página carregar
document.addEventListener('DOMContentLoaded', function() {
    // Verificar se estamos na página de visualização de chamado
    const chatContainer = document.getElementById('chat-container');
    if (!chatContainer) return;
    
    // Obter o ID do chamado da URL
    const ticketId = window.location.pathname.split('/').pop();
    
    // Inicializar o Socket.IO
    initializeSocket(ticketId);
    
    // Carregar mensagens anteriores
    loadMessages(ticketId);
    
    // Configurar o envio de mensagens
    setupMessageSending(ticketId);
});

// Inicializar a conexão Socket.IO
function initializeSocket(ticketId) {
    socket = io();
    
    // Entrar na sala do chamado
    socket.emit('join', { ticket_id: ticketId });
    
    // Ouvir por novas mensagens
    socket.on('message', function(data) {
        // Adicionar a mensagem ao chat se for do chamado atual
        if (data.ticket_id == ticketId) {
            // Garantir compatibilidade com o novo formato de dados
            const messageData = {
                username: data.username || 'Usuário',
                content: data.content,
                created_at: data.created_at || new Date().toISOString(),
                is_system: data.is_system || false
            };
            addMessageToChat(messageData, false);
            scrollToBottom();
        }
    });
    
    // Ouvir por atualizações de status
    socket.on('status_update', function(data) {
        if (data.ticket_id == ticketId) {
            // Atualizar o status na interface
            const statusBadge = document.getElementById('ticket-status-badge');
            if (statusBadge) {
                statusBadge.textContent = data.status;
                updateStatusBadgeClass(statusBadge, data.status);
            }
            
            // Adicionar mensagem de sistema sobre a atualização
            const systemMessage = {
                username: 'Sistema',
                content: `O status do chamado foi alterado para: ${data.status}`,
                created_at: new Date().toISOString(),
                is_system: true
            };
            addMessageToChat(systemMessage, false);
            scrollToBottom();
        }
    });
    
    // Ouvir por atualizações de atribuição
    socket.on('assignment_update', function(data) {
        if (data.ticket_id == ticketId) {
            // Atualizar o técnico atribuído na interface
            const assignedToElement = document.getElementById('assigned-to-value');
            if (assignedToElement) {
                assignedToElement.textContent = data.assigned_to_name || 'Não atribuído';
            }
            
            // Adicionar mensagem de sistema sobre a atualização
            const systemMessage = {
                username: 'Sistema',
                content: data.assigned_to_name ? 
                    `O chamado foi atribuído para: ${data.assigned_to_name}` : 
                    'O chamado não está mais atribuído a nenhum técnico',
                created_at: new Date().toISOString(),
                is_system: true
            };
            addMessageToChat(systemMessage, false);
            scrollToBottom();
        }
    });
}

// Carregar mensagens anteriores do chamado
function loadMessages(ticketId) {
    fetch(`/api/messages/${ticketId}`)
        .then(response => response.json())
        .then(data => {
            // Limpar o container de chat
            const chatContainer = document.getElementById('chat-container');
            chatContainer.innerHTML = '';
            
            // Adicionar cada mensagem ao chat
            data.messages.forEach(message => {
                addMessageToChat(message, true);
            });
            
            // Rolar para o final do chat
            scrollToBottom();
        })
        .catch(error => {
            console.error('Erro ao carregar mensagens:', error);
        });
}

// Configurar o envio de mensagens
function setupMessageSending(ticketId) {
    const messageForm = document.getElementById('message-form');
    const messageInput = document.getElementById('message-input');
    
    messageForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        const content = messageInput.value.trim();
        if (!content) return;
        
        // Enviar a mensagem via Socket.IO
        socket.emit('send_message', {
            ticket_id: ticketId,
            content: content
        });
        
        // Limpar o campo de entrada
        messageInput.value = '';
    });
    
    // Permitir envio com Enter
    messageInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            messageForm.dispatchEvent(new Event('submit'));
        }
    });
}

// Adicionar uma mensagem ao container de chat
function addMessageToChat(message, isHistorical) {
    const chatContainer = document.getElementById('chat-container');
    const currentUser = document.getElementById('current-username').value;
    
    // Criar o elemento de mensagem
    const messageElement = document.createElement('div');
    
    // Verificar se é uma mensagem do sistema
    if (message.is_system) {
        messageElement.className = 'message message-system text-center my-3';
        messageElement.innerHTML = `
            <div class="alert alert-info py-2 px-3 d-inline-block">
                ${message.content}
            </div>
            <div class="message-time small text-muted">
                ${formatDateTime(message.created_at)}
            </div>
        `;
    } else {
        // Determinar se a mensagem é do usuário atual ou de outro usuário
        const isCurrentUser = message.username === currentUser;
        messageElement.className = `message ${isCurrentUser ? 'message-user' : 'message-other'} ${isHistorical ? '' : 'fade-in'}`;
        
        messageElement.innerHTML = `
            <div class="message-sender fw-bold">
                ${isCurrentUser ? 'Você' : message.username}
            </div>
            <div class="message-content">
                ${message.content}
            </div>
            <div class="message-info text-end">
                ${formatDateTime(message.created_at)}
            </div>
        `;
    }
    
    // Adicionar a mensagem ao container
    chatContainer.appendChild(messageElement);
}

// Formatar data e hora para exibição
function formatDateTime(dateTimeStr) {
    const date = new Date(dateTimeStr);
    return date.toLocaleString('pt-BR', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Rolar o chat para o final
function scrollToBottom() {
    const chatContainer = document.getElementById('chat-container');
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

// Atualizar a classe do badge de status
function updateStatusBadgeClass(badge, status) {
    // Remover todas as classes de badge
    badge.classList.remove('badge-primary', 'badge-success', 'badge-warning', 'badge-danger', 'badge-secondary');
    
    // Adicionar a classe apropriada com base no status
    switch(status.toLowerCase()) {
        case 'aberto':
            badge.classList.add('badge-primary');
            break;
        case 'em andamento':
            badge.classList.add('badge-warning');
            break;
        case 'resolvido':
            badge.classList.add('badge-success');
            break;
        case 'fechado':
            badge.classList.add('badge-secondary');
            break;
        case 'crítico':
            badge.classList.add('badge-danger');
            break;
        default:
            badge.classList.add('badge-primary');
    }
}