// Global variables
let currentPage = 1;
let totalPages = 1;
let logsPerPage = 10;
let attackLogs = [];
let statsData = {};

// Chart objects
let attackTrendChart;
let attackTypeChart;
let targetedEndpointsChart;
let riskDistributionChart;

// DOM Ready
document.addEventListener('DOMContentLoaded', function() {
    // Initialize
    fetchDashboardStats();
    fetchAttackLogs();
    
    // Event listeners
    document.getElementById('refresh-logs').addEventListener('click', fetchAttackLogs);
    document.getElementById('export-csv').addEventListener('click', exportLogsCSV);
    document.getElementById('export-pdf').addEventListener('click', exportLogsPDF);
    
    // Logs per page selector
    document.getElementById('logsPerPage').addEventListener('change', function() {
        logsPerPage = parseInt(this.value);
        currentPage = 1;
        fetchAttackLogs();
    });
});

// Fetch dashboard statistics
function fetchDashboardStats() {
    fetch('/api/stats')
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            return response.json();
        })
        .then(data => {
            statsData = data;
            updateStatsCards(data);
            initializeCharts(data);
        })
        .catch(error => {
            console.error('Error fetching dashboard stats:', error);
            showErrorMessage('Failed to load dashboard statistics. Please try again later.');
        });
}

// Update stats cards with data
function updateStatsCards(data) {
    document.getElementById('total-attacks-today').textContent = data.total_attacks_today;
    document.getElementById('high-risk-ips').textContent = data.high_risk_ips;
    document.getElementById('unique-attackers').textContent = data.unique_attackers_today;
    document.getElementById('weekly-total').textContent = data.total_attacks_week;
    
    // Calculate change percentage (mock data for now)
    const changePercent = 12.5;
    document.getElementById('attacks-change-pct').textContent = changePercent.toFixed(1);
    
    // Update icon based on change
    const attacksChangeIcon = document.querySelector('#attacks-change i');
    if (changePercent > 0) {
        attacksChangeIcon.className = 'fas fa-arrow-up text-danger';
    } else {
        attacksChangeIcon.className = 'fas fa-arrow-down text-success';
    }
}

// Initialize all charts
function initializeCharts(data) {
    initializeAttackTrendChart(data.daily_counts);
    initializeAttackTypeChart(data.attack_types);
    initializeTargetedEndpointsChart(data.endpoints);
    initializeRiskDistributionChart(data.risk_distribution);
}

// Initialize Attack Trend Chart
function initializeAttackTrendChart(dailyCounts) {
    const ctx = document.getElementById('attackTrendChart').getContext('2d');
    
    // Prepare data
    const labels = dailyCounts.map(item => item.date);
    const attackData = dailyCounts.map(item => item.count);
    
    // Destroy existing chart if it exists
    if (attackTrendChart) {
        attackTrendChart.destroy();
    }
    
    // Create chart
    attackTrendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Number of Attacks',
                data: attackData,
                backgroundColor: 'rgba(0, 123, 255, 0.1)',
                borderColor: 'rgba(0, 123, 255, 1)',
                borderWidth: 2,
                tension: 0.3,
                fill: true,
                pointBackgroundColor: 'rgba(0, 123, 255, 1)',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 4
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                    backgroundColor: 'rgba(0, 0, 0, 0.8)'
                }
            },
            scales: {
                x: {
                    grid: {
                        color: 'rgba(255, 255, 255, 0.05)'
                    },
                    ticks: {
                        color: '#aaa'
                    }
                },
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(255, 255, 255, 0.05)'
                    },
                    ticks: {
                        color: '#aaa'
                    }
                }
            }
        }
    });
}

// Initialize Attack Type Chart
function initializeAttackTypeChart(attackTypes) {
    const ctx = document.getElementById('attackTypeChart').getContext('2d');
    
    // Prepare data
    const labels = Object.keys(attackTypes);
    const data = Object.values(attackTypes);
    
    // Destroy existing chart if it exists
    if (attackTypeChart) {
        attackTypeChart.destroy();
    }
    
    // Color mapping for attack types
    const backgroundColors = [
        'rgba(220, 53, 69, 0.8)',    // Danger/Red - most severe
        'rgba(255, 193, 7, 0.8)',    // Warning/Yellow
        'rgba(0, 123, 255, 0.8)',    // Primary/Blue
        'rgba(40, 167, 69, 0.8)'     // Success/Green - least severe
    ];
    
    // Create chart
    attackTypeChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: backgroundColors.slice(0, labels.length),
                borderColor: 'rgba(30, 30, 30, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'right',
                    labels: {
                        color: '#ddd',
                        padding: 15,
                        usePointStyle: true
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)'
                }
            },
            cutout: '65%'
        }
    });
}

// Initialize Targeted Endpoints Chart
function initializeTargetedEndpointsChart(endpoints) {
    const ctx = document.getElementById('targetedEndpointsChart').getContext('2d');
    
    // Prepare data
    const labels = Object.keys(endpoints);
    const data = Object.values(endpoints);
    
    // Destroy existing chart if it exists
    if (targetedEndpointsChart) {
        targetedEndpointsChart.destroy();
    }
    
    // Create chart
    targetedEndpointsChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Number of Attacks',
                data: data,
                backgroundColor: 'rgba(23, 162, 184, 0.8)',
                borderColor: 'rgba(23, 162, 184, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)'
                }
            },
            scales: {
                x: {
                    grid: {
                        color: 'rgba(255, 255, 255, 0.05)'
                    },
                    ticks: {
                        color: '#aaa'
                    }
                },
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(255, 255, 255, 0.05)'
                    },
                    ticks: {
                        color: '#aaa'
                    }
                }
            }
        }
    });
}

// Initialize Risk Distribution Chart
function initializeRiskDistributionChart(riskDistribution) {
    const ctx = document.getElementById('riskDistributionChart').getContext('2d');
    
    // Prepare data
    const labels = Object.keys(riskDistribution);
    const data = Object.values(riskDistribution);
    
    // Destroy existing chart if it exists
    if (riskDistributionChart) {
        riskDistributionChart.destroy();
    }
    
    // Color mapping for risk levels
    const backgroundColors = {
        'Critical': 'rgba(220, 53, 69, 0.8)',   // Danger/Red
        'High': 'rgba(255, 193, 7, 0.8)',       // Warning/Yellow
        'Medium': 'rgba(0, 123, 255, 0.8)',     // Primary/Blue
        'Low': 'rgba(40, 167, 69, 0.8)'         // Success/Green
    };
    
    // Convert to chart colors array
    const colors = labels.map(label => backgroundColors[label]);
    
    // Create chart
    riskDistributionChart = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: colors,
                borderColor: 'rgba(30, 30, 30, 1)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'right',
                    labels: {
                        color: '#ddd',
                        padding: 15,
                        usePointStyle: true
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)'
                }
            }
        }
    });
}

// Fetch attack logs
function fetchAttackLogs() {
    const url = `/api/logs?page=${currentPage}&per_page=${logsPerPage}`;
    
    fetch(url)
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            return response.json();
        })
        .then(data => {
            attackLogs = data.logs;
            totalPages = data.pages;
            updateLogsTable(data.logs);
            updatePagination(data.current_page, data.pages);
        })
        .catch(error => {
            console.error('Error fetching attack logs:', error);
            showErrorMessage('Failed to load attack logs. Please try again later.');
        });
}

// Update logs table with fetched data
function updateLogsTable(logs) {
    const tableBody = document.getElementById('attackLogBody');
    
    // Clear existing rows
    tableBody.innerHTML = '';
    
    if (logs.length === 0) {
        const emptyRow = document.createElement('tr');
        emptyRow.innerHTML = '<td colspan="7" class="text-center">No attack logs found</td>';
        tableBody.appendChild(emptyRow);
        return;
    }
    
    // Add new rows
    logs.forEach(log => {
        const row = document.createElement('tr');
        
        // Determine risk class for styling
        let riskClass = '';
        if (log.risk_score >= 80) {
            riskClass = 'risk-critical';
        } else if (log.risk_score >= 60) {
            riskClass = 'risk-high';
        } else if (log.risk_score >= 30) {
            riskClass = 'risk-medium';
        } else {
            riskClass = 'risk-low';
        }
        
        // Create row content
        row.innerHTML = `
            <td>${log.id}</td>
            <td>${log.timestamp}</td>
            <td>${log.ip_address}</td>
            <td>${log.endpoint}</td>
            <td>${log.attack_type}</td>
            <td class="${riskClass}">${log.risk_score.toFixed(1)}</td>
            <td>
                <button class="btn btn-sm btn-outline-info view-details" data-log-id="${log.id}">
                    <i class="fas fa-eye"></i> View
                </button>
            </td>
        `;
        
        tableBody.appendChild(row);
    });
    
    // Add event listeners to detail buttons
    document.querySelectorAll('.view-details').forEach(button => {
        button.addEventListener('click', function() {
            const logId = parseInt(this.getAttribute('data-log-id'));
            showLogDetails(logId);
        });
    });
}

// Update pagination controls
function updatePagination(currentPage, totalPages) {
    const paginationElement = document.getElementById('pagination');
    paginationElement.innerHTML = '';
    
    if (totalPages <= 1) {
        return;
    }
    
    // Previous button
    const prevButton = document.createElement('button');
    prevButton.className = 'btn btn-sm btn-outline-secondary';
    prevButton.innerHTML = '<i class="fas fa-chevron-left"></i>';
    prevButton.disabled = currentPage === 1;
    prevButton.addEventListener('click', () => {
        if (currentPage > 1) {
            currentPage--;
            fetchAttackLogs();
        }
    });
    paginationElement.appendChild(prevButton);
    
    // Page buttons
    const maxVisiblePages = 5;
    let startPage = Math.max(1, currentPage - Math.floor(maxVisiblePages / 2));
    let endPage = Math.min(totalPages, startPage + maxVisiblePages - 1);
    
    // Adjust startPage if we're near the end
    if (endPage - startPage + 1 < maxVisiblePages) {
        startPage = Math.max(1, endPage - maxVisiblePages + 1);
    }
    
    // First page button if needed
    if (startPage > 1) {
        const firstPageButton = document.createElement('button');
        firstPageButton.className = 'btn btn-sm btn-outline-secondary';
        firstPageButton.textContent = '1';
        firstPageButton.addEventListener('click', () => {
            currentPage = 1;
            fetchAttackLogs();
        });
        paginationElement.appendChild(firstPageButton);
        
        // Ellipsis if needed
        if (startPage > 2) {
            const ellipsis = document.createElement('button');
            ellipsis.className = 'btn btn-sm btn-outline-secondary disabled';
            ellipsis.innerHTML = '&hellip;';
            paginationElement.appendChild(ellipsis);
        }
    }
    
    // Page number buttons
    for (let i = startPage; i <= endPage; i++) {
        const pageButton = document.createElement('button');
        pageButton.className = `btn btn-sm btn-outline-secondary ${i === currentPage ? 'active' : ''}`;
        pageButton.textContent = i;
        pageButton.addEventListener('click', () => {
            currentPage = i;
            fetchAttackLogs();
        });
        paginationElement.appendChild(pageButton);
    }
    
    // Last page button if needed
    if (endPage < totalPages) {
        // Ellipsis if needed
        if (endPage < totalPages - 1) {
            const ellipsis = document.createElement('button');
            ellipsis.className = 'btn btn-sm btn-outline-secondary disabled';
            ellipsis.innerHTML = '&hellip;';
            paginationElement.appendChild(ellipsis);
        }
        
        const lastPageButton = document.createElement('button');
        lastPageButton.className = 'btn btn-sm btn-outline-secondary';
        lastPageButton.textContent = totalPages;
        lastPageButton.addEventListener('click', () => {
            currentPage = totalPages;
            fetchAttackLogs();
        });
        paginationElement.appendChild(lastPageButton);
    }
    
    // Next button
    const nextButton = document.createElement('button');
    nextButton.className = 'btn btn-sm btn-outline-secondary';
    nextButton.innerHTML = '<i class="fas fa-chevron-right"></i>';
    nextButton.disabled = currentPage === totalPages;
    nextButton.addEventListener('click', () => {
        if (currentPage < totalPages) {
            currentPage++;
            fetchAttackLogs();
        }
    });
    paginationElement.appendChild(nextButton);
}

// Show log details in modal
function showLogDetails(logId) {
    const log = attackLogs.find(item => item.id === logId);
    
    if (!log) {
        console.error('Log not found');
        return;
    }
    
    // Fill modal with log details
    document.getElementById('modal-id').textContent = log.id;
    document.getElementById('modal-ip').textContent = log.ip_address;
    document.getElementById('modal-timestamp').textContent = log.timestamp;
    document.getElementById('modal-endpoint').textContent = log.endpoint;
    document.getElementById('modal-attack-type').textContent = log.attack_type;
    document.getElementById('modal-risk-score').textContent = log.risk_score.toFixed(1);
    document.getElementById('modal-risk-level').textContent = log.risk_label;
    document.getElementById('modal-user-agent').textContent = log.user_agent;
    
    // Format input data as JSON
    try {
        const inputData = JSON.parse(log.input_data);
        document.getElementById('modal-input-data').textContent = JSON.stringify(inputData, null, 2);
    } catch (e) {
        document.getElementById('modal-input-data').textContent = log.input_data;
    }
    
    // Apply risk level color
    const riskLevelElement = document.getElementById('modal-risk-level');
    riskLevelElement.className = '';
    if (log.risk_score >= 80) {
        riskLevelElement.classList.add('risk-critical');
    } else if (log.risk_score >= 60) {
        riskLevelElement.classList.add('risk-high');
    } else if (log.risk_score >= 30) {
        riskLevelElement.classList.add('risk-medium');
    } else {
        riskLevelElement.classList.add('risk-low');
    }
    
    // Show the modal
    const modal = new bootstrap.Modal(document.getElementById('logDetailsModal'));
    modal.show();
}

// Export logs as CSV
function exportLogsCSV() {
    alert('CSV export functionality would be implemented here');
    // In a real implementation, this would fetch all logs and convert to CSV
}

// Export logs as PDF
function exportLogsPDF() {
    alert('PDF export functionality would be implemented here');
    // In a real implementation, this would generate a PDF report
}

// Show error message
function showErrorMessage(message) {
    // Create alert element
    const alertElement = document.createElement('div');
    alertElement.className = 'alert alert-danger alert-dismissible fade show';
    alertElement.role = 'alert';
    alertElement.innerHTML = `
        <strong>Error:</strong> ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    
    // Insert at top of dashboard
    const dashboardContainer = document.querySelector('.dashboard-container');
    dashboardContainer.insertBefore(alertElement, dashboardContainer.firstChild);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        const bsAlert = new bootstrap.Alert(alertElement);
        bsAlert.close();
    }, 5000);
}
