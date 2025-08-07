// Funções para o dashboard
document.addEventListener('DOMContentLoaded', function() {
    // Verificar se estamos na página do dashboard
    const dashboardStats = document.getElementById('dashboard-stats');
    if (!dashboardStats) return;
    
    // Carregar estatísticas
    loadStatistics();
    
    // Configurar filtros de chamados
    setupTicketFilters();
    
    // Configurar ordenação da tabela
    setupTableSorting();
});

// Carregar estatísticas do dashboard
function loadStatistics() {
    fetch('/api/statistics')
        .then(response => response.json())
        .then(data => {
            // Atualizar os contadores
            document.getElementById('total-tickets').textContent = data.total || 0;
            document.getElementById('open-tickets').textContent = data.open || 0;
            document.getElementById('in-progress-tickets').textContent = data.in_progress || 0;
            document.getElementById('resolved-tickets').textContent = data.resolved || 0;
            
            // Se houver dados para o gráfico, criar o gráfico
            if (data.chart_data && typeof Chart !== 'undefined') {
                createStatusChart(data.chart_data);
            }
        })
        .catch(error => {
            console.error('Erro ao carregar estatísticas:', error);
        });
}

// Criar gráfico de status dos chamados
function createStatusChart(chartData) {
    const ctx = document.getElementById('tickets-chart');
    if (!ctx) return;
    
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Aberto', 'Em Andamento', 'Resolvido', 'Fechado'],
            datasets: [{
                data: [
                    chartData.open || 0,
                    chartData.in_progress || 0,
                    chartData.resolved || 0,
                    chartData.closed || 0
                ],
                backgroundColor: [
                    '#3498db', // Azul para Aberto
                    '#f39c12', // Laranja para Em Andamento
                    '#2ecc71', // Verde para Resolvido
                    '#95a5a6'  // Cinza para Fechado
                ],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.raw || 0;
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = Math.round((value / total) * 100);
                            return `${label}: ${value} (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

// Configurar filtros para a tabela de chamados
function setupTicketFilters() {
    const statusFilter = document.getElementById('status-filter');
    const priorityFilter = document.getElementById('priority-filter');
    const searchInput = document.getElementById('ticket-search');
    
    // Função para aplicar filtros
    function applyFilters() {
        const statusValue = statusFilter ? statusFilter.value : '';
        const priorityValue = priorityFilter ? priorityFilter.value : '';
        const searchValue = searchInput ? searchInput.value.toLowerCase() : '';
        
        const rows = document.querySelectorAll('#tickets-table tbody tr');
        
        rows.forEach(row => {
            const status = row.querySelector('.ticket-status').textContent.trim();
            const priority = row.querySelector('.ticket-priority').textContent.trim();
            const title = row.querySelector('.ticket-title').textContent.toLowerCase();
            const creator = row.querySelector('.ticket-creator').textContent.toLowerCase();
            
            // Verificar se a linha atende a todos os filtros
            const matchesStatus = statusValue === '' || status === statusValue;
            const matchesPriority = priorityValue === '' || priority === priorityValue;
            const matchesSearch = searchValue === '' || 
                                 title.includes(searchValue) || 
                                 creator.includes(searchValue);
            
            // Mostrar ou ocultar a linha com base nos filtros
            if (matchesStatus && matchesPriority && matchesSearch) {
                row.style.display = '';
            } else {
                row.style.display = 'none';
            }
        });
        
        // Atualizar contador de resultados
        updateFilterResults();
    }
    
    // Adicionar event listeners para os filtros
    if (statusFilter) statusFilter.addEventListener('change', applyFilters);
    if (priorityFilter) priorityFilter.addEventListener('change', applyFilters);
    if (searchInput) {
        searchInput.addEventListener('input', applyFilters);
        // Limpar pesquisa com o botão X
        const clearSearchBtn = document.getElementById('clear-search');
        if (clearSearchBtn) {
            clearSearchBtn.addEventListener('click', function() {
                searchInput.value = '';
                applyFilters();
            });
        }
    }
    
    // Botão para limpar todos os filtros
    const clearFiltersBtn = document.getElementById('clear-filters');
    if (clearFiltersBtn) {
        clearFiltersBtn.addEventListener('click', function() {
            if (statusFilter) statusFilter.value = '';
            if (priorityFilter) priorityFilter.value = '';
            if (searchInput) searchInput.value = '';
            applyFilters();
        });
    }
}

// Atualizar contador de resultados filtrados
function updateFilterResults() {
    const visibleRows = document.querySelectorAll('#tickets-table tbody tr:not([style*="display: none"])');
    const totalRows = document.querySelectorAll('#tickets-table tbody tr');
    const resultsCounter = document.getElementById('filter-results');
    
    if (resultsCounter) {
        resultsCounter.textContent = `Exibindo ${visibleRows.length} de ${totalRows.length} chamados`;
    }
}

// Configurar ordenação da tabela
function setupTableSorting() {
    const table = document.getElementById('tickets-table');
    if (!table) return;
    
    const headers = table.querySelectorAll('th[data-sort]');
    
    headers.forEach(header => {
        header.addEventListener('click', function() {
            const column = this.dataset.sort;
            const direction = this.dataset.direction === 'asc' ? 'desc' : 'asc';
            
            // Remover direção de todas as colunas
            headers.forEach(h => {
                h.dataset.direction = '';
                h.querySelector('i').className = 'bi bi-arrow-down-up text-muted';
            });
            
            // Definir direção para a coluna clicada
            this.dataset.direction = direction;
            
            // Atualizar ícone
            const icon = this.querySelector('i');
            icon.className = direction === 'asc' ? 
                'bi bi-sort-down text-primary' : 
                'bi bi-sort-up text-primary';
            
            // Ordenar a tabela
            sortTable(table, column, direction);
        });
    });
}

// Função para ordenar a tabela
function sortTable(table, column, direction) {
    const tbody = table.querySelector('tbody');
    const rows = Array.from(tbody.querySelectorAll('tr'));
    
    // Ordenar as linhas
    const sortedRows = rows.sort((a, b) => {
        const aValue = a.querySelector(`td[data-${column}]`).dataset[column] || 
                      a.querySelector(`td[data-${column}]`).textContent.trim();
        const bValue = b.querySelector(`td[data-${column}]`).dataset[column] || 
                      b.querySelector(`td[data-${column}]`).textContent.trim();
        
        // Verificar se os valores são datas
        if (column === 'date') {
            return direction === 'asc' ? 
                new Date(aValue) - new Date(bValue) : 
                new Date(bValue) - new Date(aValue);
        }
        
        // Ordenação de texto
        return direction === 'asc' ? 
            aValue.localeCompare(bValue) : 
            bValue.localeCompare(aValue);
    });
    
    // Limpar e adicionar as linhas ordenadas
    while (tbody.firstChild) {
        tbody.removeChild(tbody.firstChild);
    }
    
    sortedRows.forEach(row => {
        tbody.appendChild(row);
    });
}