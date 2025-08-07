// Gerenciamento de notificações sonoras

// Função para reproduzir o som de notificação
function playNotificationSound() {
    const notificationSound = document.getElementById('notification-sound');
    if (notificationSound) {
        // Reiniciar o áudio para garantir que ele toque mesmo se já estiver tocando
        notificationSound.pause();
        notificationSound.currentTime = 0;
        
        // Reproduzir o som
        notificationSound.play().catch(error => {
            console.error('Erro ao reproduzir som de notificação:', error);
        });
    }
}

// Função para verificar se a página está visível
function isPageVisible() {
    return !document.hidden;
}

// Função para verificar se o usuário está na página do chamado específico
function isUserOnTicketPage(ticketId) {
    // Verificar se estamos na página de visualização de chamado
    const pathParts = window.location.pathname.split('/');
    const currentPage = pathParts[1];
    const currentId = pathParts[2];
    
    return currentPage === 'ticket' && currentId === ticketId.toString();
}

// Inicializar as notificações quando o documento estiver pronto
document.addEventListener('DOMContentLoaded', function() {
    // Verificar se o Socket.IO está disponível (definido em chat.js)
    if (typeof io !== 'undefined') {
        // Esperar um pouco para garantir que o socket já foi inicializado em chat.js
        setTimeout(function() {
            // Verificar se o socket foi inicializado
            if (typeof socket !== 'undefined') {
                // Ouvir por novos chamados (evento personalizado que será emitido pelo servidor)
                socket.on('new_ticket', function(data) {
                    // Reproduzir som de notificação para novos chamados
                    playNotificationSound();
                    
                    // Opcionalmente, mostrar uma notificação visual
                    if (!isPageVisible()) {
                        // Mostrar notificação do navegador se a página não estiver visível
                        if (Notification.permission === 'granted') {
                            new Notification('Novo Chamado', {
                                body: `Novo chamado criado: ${data.title}`,
                                icon: '/static/favicon.ico'
                            });
                        }
                    }
                });
                
                // Ouvir por novas mensagens
                socket.on('message', function(data) {
                    // Verificar se o usuário não está na página do chamado
                    if (!isUserOnTicketPage(data.ticket_id) || !isPageVisible()) {
                        // Reproduzir som de notificação
                        playNotificationSound();
                        
                        // Opcionalmente, mostrar uma notificação visual
                        if (!isPageVisible() && Notification.permission === 'granted') {
                            new Notification('Nova Mensagem', {
                                body: `${data.username}: ${data.content}`,
                                icon: '/static/favicon.ico'
                            });
                        }
                    }
                });
                
                // Solicitar permissão para notificações do navegador
                if (Notification.permission !== 'granted' && Notification.permission !== 'denied') {
                    Notification.requestPermission();
                }
            }
        }, 1000); // Esperar 1 segundo para garantir que o socket foi inicializado
    }
});