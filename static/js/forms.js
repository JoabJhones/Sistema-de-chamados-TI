// Validação de formulários
document.addEventListener('DOMContentLoaded', function() {
    // Validação do formulário de registro
    const registerForm = document.getElementById('register-form');
    if (registerForm) {
        registerForm.addEventListener('submit', validateRegisterForm);
    }
    
    // Validação do formulário de novo chamado
    const newTicketForm = document.getElementById('new-ticket-form');
    if (newTicketForm) {
        newTicketForm.addEventListener('submit', validateNewTicketForm);
    }
    
    // Validação do formulário de login
    const loginForm = document.getElementById('login-form');
    if (loginForm) {
        loginForm.addEventListener('submit', validateLoginForm);
    }
});

// Validação do formulário de registro
function validateRegisterForm(e) {
    const usernameInput = document.getElementById('username');
    const emailInput = document.getElementById('email');
    const passwordInput = document.getElementById('password');
    const confirmPasswordInput = document.getElementById('confirm_password');
    
    let isValid = true;
    
    // Limpar mensagens de erro anteriores
    clearErrors();
    
    // Validar nome de usuário
    if (usernameInput.value.trim().length < 3) {
        showError(usernameInput, 'O nome de usuário deve ter pelo menos 3 caracteres');
        isValid = false;
    }
    
    // Validar email
    if (!isValidEmail(emailInput.value.trim())) {
        showError(emailInput, 'Por favor, insira um endereço de email válido');
        isValid = false;
    }
    
    // Validar senha
    if (passwordInput.value.length < 6) {
        showError(passwordInput, 'A senha deve ter pelo menos 6 caracteres');
        isValid = false;
    }
    
    // Validar confirmação de senha
    if (passwordInput.value !== confirmPasswordInput.value) {
        showError(confirmPasswordInput, 'As senhas não coincidem');
        isValid = false;
    }
    
    if (!isValid) {
        e.preventDefault();
    }
}

// Validação do formulário de novo chamado
function validateNewTicketForm(e) {
    const titleInput = document.getElementById('title');
    const descriptionInput = document.getElementById('description');
    
    let isValid = true;
    
    // Limpar mensagens de erro anteriores
    clearErrors();
    
    // Validar título
    if (titleInput.value.trim().length < 5) {
        showError(titleInput, 'O título deve ter pelo menos 5 caracteres');
        isValid = false;
    }
    
    // Validar descrição
    if (descriptionInput.value.trim().length < 20) {
        showError(descriptionInput, 'A descrição deve ter pelo menos 20 caracteres');
        isValid = false;
    }
    
    if (!isValid) {
        e.preventDefault();
    }
}

// Validação do formulário de login
function validateLoginForm(e) {
    const usernameInput = document.getElementById('username');
    const passwordInput = document.getElementById('password');
    
    let isValid = true;
    
    // Limpar mensagens de erro anteriores
    clearErrors();
    
    // Validar nome de usuário
    if (usernameInput.value.trim() === '') {
        showError(usernameInput, 'Por favor, insira seu nome de usuário');
        isValid = false;
    }
    
    // Validar senha
    if (passwordInput.value === '') {
        showError(passwordInput, 'Por favor, insira sua senha');
        isValid = false;
    }
    
    if (!isValid) {
        e.preventDefault();
    }
}

// Função para exibir mensagem de erro
function showError(input, message) {
    const formGroup = input.closest('.mb-3');
    const errorElement = document.createElement('div');
    errorElement.className = 'invalid-feedback d-block';
    errorElement.textContent = message;
    formGroup.appendChild(errorElement);
    input.classList.add('is-invalid');
}

// Função para limpar mensagens de erro
function clearErrors() {
    document.querySelectorAll('.invalid-feedback').forEach(el => el.remove());
    document.querySelectorAll('.is-invalid').forEach(el => el.classList.remove('is-invalid'));
}

// Função para validar email
function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

// Função para validar campos em tempo real
function setupLiveValidation() {
    // Validação em tempo real para o formulário de registro
    const registerInputs = document.querySelectorAll('#register-form input');
    registerInputs.forEach(input => {
        input.addEventListener('blur', function() {
            validateField(this);
        });
    });
    
    // Validação em tempo real para o formulário de novo chamado
    const newTicketInputs = document.querySelectorAll('#new-ticket-form input, #new-ticket-form textarea');
    newTicketInputs.forEach(input => {
        input.addEventListener('blur', function() {
            validateField(this);
        });
    });
}

// Validar campo individual
function validateField(field) {
    // Limpar erro anterior deste campo
    const formGroup = field.closest('.mb-3');
    if (formGroup) {
        const previousError = formGroup.querySelector('.invalid-feedback');
        if (previousError) previousError.remove();
        field.classList.remove('is-invalid');
    }
    
    // Validar com base no ID do campo
    switch(field.id) {
        case 'username':
            if (field.value.trim().length < 3) {
                showError(field, 'O nome de usuário deve ter pelo menos 3 caracteres');
            }
            break;
        case 'email':
            if (!isValidEmail(field.value.trim())) {
                showError(field, 'Por favor, insira um endereço de email válido');
            }
            break;
        case 'password':
            if (field.value.length < 6) {
                showError(field, 'A senha deve ter pelo menos 6 caracteres');
            }
            break;
        case 'confirm_password':
            const passwordField = document.getElementById('password');
            if (passwordField && field.value !== passwordField.value) {
                showError(field, 'As senhas não coincidem');
            }
            break;
        case 'title':
            if (field.value.trim().length < 5) {
                showError(field, 'O título deve ter pelo menos 5 caracteres');
            }
            break;
        case 'description':
            if (field.value.trim().length < 20) {
                showError(field, 'A descrição deve ter pelo menos 20 caracteres');
            }
            break;
    }
}

// Inicializar validação em tempo real quando o DOM estiver carregado
document.addEventListener('DOMContentLoaded', setupLiveValidation);