// static/js/reports.js

function initializeAllCharts() {
    // Safety check to ensure the Chart object is available
    if (typeof Chart === 'undefined') {
        console.error("Chart.js library has not been loaded yet.");
        return;
    }

    // Define all chart and data elements
    const chartConfigs = [
        { chartId: "ticketTrendsChart", dataId: "ticket-trends-data", initFunc: initTicketTrendsChart },
        { chartId: "employeeDistributionChart", dataId: "employee-distribution-data", initFunc: initEmployeeDistributionChart },
        { chartId: "clientDistributionChart", dataId: "client-distribution-data", initFunc: initClientDistributionChart },
        { chartId: "ticketStatusDistributionChart", dataId: "ticket-status-distribution-data", initFunc: initTicketStatusDistributionChart },
        { chartId: "userRegistrationTrendsChart", dataId: "user-registration-trends-data", initFunc: initUserRegistrationTrendsChart },
        { chartId: "userRoleDistributionChart", dataId: "user-role-distribution-data", initFunc: initUserRoleDistributionChart },
        { chartId: "ticketCreationTrendsChart", dataId: "ticket-creation-trends-data", initFunc: initTicketCreationTrendsChart },
        { chartId: "ticketPriorityDistributionChart", dataId: "ticket-priority-distribution-data", initFunc: initTicketPriorityDistributionChart },
        { chartId: "ticketsByAssigneeChart", dataId: "tickets-by-assignee-data", initFunc: initTicketsByAssigneeChart }
    ];

    chartConfigs.forEach(config => {
        const chartElement = document.getElementById(config.chartId);
        const dataElement = document.getElementById(config.dataId);

        if (chartElement && dataElement) {
            config.initFunc();
        } else {
            // console.warn(`Skipping chart initialization for ${config.chartId}: Missing canvas or data element.`);
        }
    });
}

function initTicketTrendsChart() {
    try {
        var ctxTrends = document.getElementById("ticketTrendsChart");
        var ticketTrendsData = JSON.parse(document.getElementById('ticket-trends-data').textContent);
        
        new Chart(ctxTrends, {
            type: 'line',
            data: {
                labels: ticketTrendsData.labels,
                datasets: [{
                    label: "Tickets Created",
                    lineTension: 0.3,
                    backgroundColor: "rgba(78, 115, 223, 0.05)",
                    borderColor: "rgba(78, 115, 223, 1)",
                    pointRadius: 3,
                    pointBackgroundColor: "rgba(78, 115, 223, 1)",
                    pointBorderColor: "rgba(78, 115, 223, 1)",
                    pointHoverRadius: 3,
                    pointHoverBackgroundColor: "rgba(78, 115, 223, 1)",
                    pointHoverBorderColor: "rgba(78, 115, 223, 1)",
                    pointHitRadius: 10,
                    pointBorderWidth: 2,
                    data: ticketTrendsData.tickets_created,
                }, {
                    label: "Tickets Resolved",
                    lineTension: 0.3,
                    backgroundColor: "rgba(28, 200, 138, 0.05)",
                    borderColor: "rgba(28, 200, 138, 1)",
                    pointRadius: 3,
                    pointBackgroundColor: "rgba(28, 200, 138, 1)",
                    pointBorderColor: "rgba(28, 200, 138, 1)",
                    pointHoverRadius: 3,
                    pointHoverBackgroundColor: "rgba(28, 200, 138, 1)",
                    pointHoverBorderColor: "rgba(28, 200, 138, 1)",
                    pointHitRadius: 10,
                    pointBorderWidth: 2,
                    data: ticketTrendsData.tickets_completed,
                }],
            },
            options: {
                maintainAspectRatio: false,
                layout: {
                    padding: { left: 10, right: 25, top: 25, bottom: 0 }
                },
                scales: {
                    x: {
                        type: 'category',
                        grid: { display: false, drawBorder: false },
                        ticks: { maxTicksLimit: 7 }
                    },
                    y: {
                        ticks: {
                            maxTicksLimit: 5,
                            padding: 10,
                            callback: function(value, index, values) {
                                return number_format(value);
                            }
                        },
                        grid: {
                            color: "rgb(234, 236, 244)",
                            zeroLineColor: "rgb(234, 236, 244)",
                            drawBorder: false,
                            borderDash: [2],
                            zeroLineBorderDash: [2]
                        }
                    },
                },
                plugins: {
                    tooltip: {
                        backgroundColor: "rgb(255,255,255)",
                        bodyColor: "#858796",
                        titleMarginBottom: 10,
                        titleColor: '#6e707e',
                        titleFont: { weight: 'bold' },
                        borderColor: '#dddfeb',
                        borderWidth: 1,
                        padding: { x: 15, y: 15 },
                        displayColors: false,
                        intersect: false,
                        mode: 'index',
                        caretPadding: 10,
                        callbacks: {
                            label: function(context) {
                                var label = context.dataset.label || '';
                                if (label) {
                                    label += ': ';
                                }
                                label += number_format(context.raw);
                                return label;
                            }
                        }
                    }
                }
            }
        });
    } catch (error) {
        console.error("Error initializing ticket trends chart:", error);
    }
}

function initEmployeeDistributionChart() {
    try {
        var ctxEmployee = document.getElementById("employeeDistributionChart");
        var employeeDistributionData = JSON.parse(document.getElementById('employee-distribution-data').textContent);
        var employeeLabels = ['Active', 'Inactive'];
        var employeeCounts = [0, 0];
        var employeeColors = ['#fd7e14', '#28a745'];

        employeeDistributionData.forEach(item => {
            if (item.status === 'active') {
                employeeCounts[0] = item.count;
            } else if (item.status === 'inactive') {
                employeeCounts[1] = item.count;
            }
        });

        new Chart(ctxEmployee, {
            type: 'doughnut',
            data: {
                labels: employeeLabels,
                datasets: [{
                    data: employeeCounts,
                    backgroundColor: employeeColors,
                    hoverBackgroundColor: employeeColors,
                    hoverBorderColor: "rgba(234, 236, 244, 1)",
                }],
            },
            options: {
                maintainAspectRatio: false,
                plugins: {
                    tooltip: {
                        backgroundColor: "rgb(255,255,255)",
                        bodyColor: "#858796",
                        borderColor: '#dddfeb',
                        borderWidth: 1,
                        padding: { x: 15, y: 15 },
                        displayColors: false,
                        caretPadding: 10,
                    },
                    legend: { display: false },
                },
                cutout: '80%',
            },
        });
    } catch (error) {
        console.error("Error initializing employee distribution chart:", error);
    }
}

function initClientDistributionChart() {
    try {
        var ctxClient = document.getElementById("clientDistributionChart");
        var clientDistributionData = JSON.parse(document.getElementById('client-distribution-data').textContent);
        var clientLabels = ['Active', 'Inactive'];
        var clientCounts = [0, 0];
        var clientColors = ['#fd7e14', '#28a745'];

        clientDistributionData.forEach(item => {
            if (item.status === 'active') {
                clientCounts[0] = item.count;
            } else if (item.status === 'inactive') {
                clientCounts[1] = item.count;
            }
        });

        new Chart(ctxClient, {
            type: 'doughnut',
            data: {
                labels: clientLabels,
                datasets: [{
                    data: clientCounts,
                    backgroundColor: clientColors,
                    hoverBackgroundColor: clientColors,
                    hoverBorderColor: "rgba(234, 236, 244, 1)",
                }],
            },
            options: {
                maintainAspectRatio: false,
                plugins: {
                    tooltip: {
                        backgroundColor: "rgb(255,255,255)",
                        bodyColor: "#858796",
                        borderColor: '#dddfeb',
                        borderWidth: 1,
                        padding: { x: 15, y: 15 },
                        displayColors: false,
                        caretPadding: 10,
                    },
                    legend: { display: false },
                },
                cutout: '80%',
            },
        });
    } catch (error) {
        console.error("Error initializing client distribution chart:", error);
    }
}

function initTicketStatusDistributionChart() {
    try {
        var ctxTicketStatus = document.getElementById("ticketStatusDistributionChart");
        var ticketStatusDistributionData = JSON.parse(document.getElementById('ticket-status-distribution-data').textContent);
        // Directly assign the arrays from the parsed data
        var ticketStatusLabels = ticketStatusDistributionData.labels;
        var ticketStatusCounts = ticketStatusDistributionData.counts;
        var ticketStatusColors = ticketStatusDistributionData.colors;

        console.log("Ticket Status Distribution Data (parsed):", ticketStatusDistributionData);
        console.log("Ticket Status Labels (from data):", ticketStatusLabels);
        console.log("Ticket Status Counts (from data):", ticketStatusCounts);
        console.log("Ticket Status Colors (from data):", ticketStatusColors);

        new Chart(ctxTicketStatus, {
            type: 'bar',
            data: {
                labels: ticketStatusLabels,
                datasets: [{
                    label: "Number of Tickets",
                    data: ticketStatusCounts,
                    backgroundColor: ticketStatusColors,
                    hoverBackgroundColor: ticketStatusColors,
                    borderColor: ticketStatusColors,
                    borderWidth: 1
                }],
            },
            options: {
                maintainAspectRatio: false,
                layout: {
                    padding: { left: 10, right: 25, top: 25, bottom: 0 }
                },
                scales: {
                    x: {
                        grid: { display: false, drawBorder: false },
                        ticks: { maxTicksLimit: 6 }
                    },
                    y: {
                        ticks: {
                            min: 0,
                            maxTicksLimit: 5,
                            padding: 10,
                            callback: function(value, index, values) {
                                return number_format(value);
                            }
                        },
                        grid: {
                            color: "rgb(234, 236, 244)",
                            zeroLineColor: "rgb(234, 236, 244)",
                            drawBorder: false,
                            borderDash: [2],
                            zeroLineBorderDash: [2]
                        }
                    },
                },
                plugins: {
                    tooltip: {
                        backgroundColor: "rgb(255,255,255)",
                        bodyColor: "#858796",
                        titleMarginBottom: 10,
                        titleColor: '#6e707e',
                        titleFont: { weight: 'bold' },
                        borderColor: '#dddfeb',
                        borderWidth: 1,
                        padding: { x: 15, y: 15 },
                        displayColors: false,
                        intersect: false,
                        mode: 'index',
                        caretPadding: 10,
                        callbacks: {
                            label: function(context) {
                                var label = context.dataset.label || '';
                                if (label) {
                                    label += ': ';
                                }
                                label += number_format(context.raw);
                                return label;
                            }
                        }
                    },
                    legend: {
                        display: false // Hide legend as labels are on X-axis
                    },
                }
            },
        });
    } catch (error) {
        console.error("Error initializing ticket status distribution chart:", error);
    }
}

function initUserRegistrationTrendsChart() {
    try {
        var ctxUserTrends = document.getElementById("userRegistrationTrendsChart");
        var userRegistrationTrendsData = JSON.parse(document.getElementById('user-registration-trends-data').textContent);

        new Chart(ctxUserTrends, {
            type: 'line',
            data: {
                labels: userRegistrationTrendsData.labels,
                datasets: [{
                    label: "New Users",
                    lineTension: 0.3,
                    backgroundColor: "rgba(78, 115, 223, 0.05)",
                    borderColor: "rgba(78, 115, 223, 1)",
                    pointRadius: 3,
                    pointBackgroundColor: "rgba(78, 115, 223, 1)",
                    pointBorderColor: "rgba(78, 115, 223, 1)",
                    pointHoverRadius: 3,
                    pointHoverBackgroundColor: "rgba(78, 115, 223, 1)",
                    pointHoverBorderColor: "rgba(78, 115, 223, 1)",
                    pointHitRadius: 10,
                    pointBorderWidth: 2,
                    data: userRegistrationTrendsData.new_users,
                }, {
                    label: "New Clients",
                    lineTension: 0.3,
                    backgroundColor: "rgba(28, 200, 138, 0.05)",
                    borderColor: "rgba(28, 200, 138, 1)",
                    pointRadius: 3,
                    pointBackgroundColor: "rgba(28, 200, 138, 1)",
                    pointBorderColor: "rgba(28, 200, 138, 1)",
                    pointHoverRadius: 3,
                    pointHoverBackgroundColor: "rgba(28, 200, 138, 1)",
                    pointHoverBorderColor: "rgba(28, 200, 138, 1)",
                    pointHitRadius: 10,
                    pointBorderWidth: 2,
                    data: userRegistrationTrendsData.new_clients,
                }],
            },
            options: {
                maintainAspectRatio: false,
                layout: {
                    padding: { left: 10, right: 25, top: 25, bottom: 0 }
                },
                scales: {
                    x: {
                        type: 'category',
                        grid: { display: false, drawBorder: false },
                        ticks: { maxTicksLimit: 7 }
                    },
                    y: {
                        ticks: {
                            maxTicksLimit: 5,
                            padding: 10,
                            callback: function(value, index, values) {
                                return number_format(value);
                            }
                        },
                        grid: {
                            color: "rgb(234, 236, 244)",
                            zeroLineColor: "rgb(234, 236, 244)",
                            drawBorder: false,
                            borderDash: [2],
                            zeroLineBorderDash: [2]
                        }
                    },
                },
                plugins: {
                    tooltip: {
                        backgroundColor: "rgb(255,255,255)",
                        bodyColor: "#858796",
                        titleMarginBottom: 10,
                        titleColor: '#6e707e',
                        titleFont: { weight: 'bold' },
                        borderColor: '#dddfeb',
                        borderWidth: 1,
                        padding: { x: 15, y: 15 },
                        displayColors: false,
                        intersect: false,
                        mode: 'index',
                        caretPadding: 10,
                        callbacks: {
                            label: function(context) {
                                var label = context.dataset.label || '';
                                if (label) {
                                    label += ': ';
                                }
                                label += number_format(context.raw);
                                return label;
                            }
                        }
                    }
                }
            }
        });
    } catch (error) {
        console.error("Error initializing user registration trends chart:", error);
    }
}

function initUserRoleDistributionChart() {
    try {
        var ctxUserRole = document.getElementById("userRoleDistributionChart");
        var userRoleDistributionData = JSON.parse(document.getElementById('user-role-distribution-data').textContent);
        var userRoleLabels = userRoleDistributionData.labels;
        var userRoleCounts = userRoleDistributionData.counts;
        var userRoleColors = userRoleDistributionData.colors || ['#4e73df', '#1cc88a', '#36b9cc', '#f6c23e', '#e74a3b', '#858796']; // Default colors

        new Chart(ctxUserRole, {
            type: 'doughnut',
            data: {
                labels: userRoleLabels,
                datasets: [{
                    data: userRoleCounts,
                    backgroundColor: userRoleColors,
                    hoverBackgroundColor: userRoleColors,
                    hoverBorderColor: "rgba(234, 236, 244, 1)",
                }],
            },
            options: {
                maintainAspectRatio: false,
                plugins: {
                    tooltip: {
                        backgroundColor: "rgb(255,255,255)",
                        bodyColor: "#858796",
                        borderColor: '#dddfeb',
                        borderWidth: 1,
                        padding: { x: 15, y: 15 },
                        displayColors: false,
                        caretPadding: 10,
                    },
                    legend: { display: true, position: 'bottom' }, // Display legend for role distribution
                },
                cutout: '80%',
            },
        });
    } catch (error) {
        console.error("Error initializing user role distribution chart:", error);
    }
}

function initTicketCreationTrendsChart() {
    try {
        var ctxTicketCreationTrends = document.getElementById("ticketCreationTrendsChart");
        var ticketCreationTrendsData = JSON.parse(document.getElementById('ticket-creation-trends-data').textContent);
        
        new Chart(ctxTicketCreationTrends, {
            type: 'line',
            data: {
                labels: ticketCreationTrendsData.labels,
                datasets: [{
                    label: "Tickets Created",
                    lineTension: 0.3,
                    backgroundColor: "rgba(78, 115, 223, 0.05)",
                    borderColor: "rgba(78, 115, 223, 1)",
                    pointRadius: 3,
                    pointBackgroundColor: "rgba(78, 115, 223, 1)",
                    pointBorderColor: "rgba(78, 115, 223, 1)",
                    pointHoverRadius: 3,
                    pointHoverBackgroundColor: "rgba(78, 115, 223, 1)",
                    pointHoverBorderColor: "rgba(78, 115, 223, 1)",
                    pointHitRadius: 10,
                    pointBorderWidth: 2,
                    data: ticketCreationTrendsData.new_tickets,
                }, {
                    label: "Tickets Resolved",
                    lineTension: 0.3,
                    backgroundColor: "rgba(28, 200, 138, 0.05)",
                    borderColor: "rgba(28, 200, 138, 1)",
                    pointRadius: 3,
                    pointBackgroundColor: "rgba(28, 200, 138, 1)",
                    pointBorderColor: "rgba(28, 200, 138, 1)",
                    pointHoverRadius: 3,
                    pointHoverBackgroundColor: "rgba(28, 200, 138, 1)",
                    pointHoverBorderColor: "rgba(28, 200, 138, 1)",
                    pointHitRadius: 10,
                    pointBorderWidth: 2,
                    data: ticketCreationTrendsData.tickets_resolved,
                }],
            },
            options: {
                maintainAspectRatio: false,
                layout: {
                    padding: { left: 10, right: 25, top: 25, bottom: 0 }
                },
                scales: {
                    x: {
                        type: 'category',
                        grid: { display: false, drawBorder: false },
                        ticks: { maxTicksLimit: 7 }
                    },
                    y: {
                        ticks: {
                            maxTicksLimit: 5,
                            padding: 10,
                            callback: function(value, index, values) {
                                return number_format(value);
                            }
                        },
                        grid: {
                            color: "rgb(234, 236, 244)",
                            zeroLineColor: "rgb(234, 236, 244)",
                            drawBorder: false,
                            borderDash: [2],
                            zeroLineBorderDash: [2]
                        }
                    },
                },
                plugins: {
                    tooltip: {
                        backgroundColor: "rgb(255,255,255)",
                        bodyColor: "#858796",
                        titleMarginBottom: 10,
                        titleColor: '#6e707e',
                        titleFont: { weight: 'bold' },
                        borderColor: '#dddfeb',
                        borderWidth: 1,
                        padding: { x: 15, y: 15 },
                        displayColors: false,
                        intersect: false,
                        mode: 'index',
                        caretPadding: 10,
                        callbacks: {
                            label: function(context) {
                                var label = context.dataset.label || '';
                                if (label) {
                                    label += ': ';
                                }
                                label += number_format(context.raw);
                                return label;
                            }
                        }
                    }
                }
            }
        });
    } catch (error) {
        console.error("Error initializing ticket creation trends chart:", error);
    }
}

function initTicketPriorityDistributionChart() {
    try {
        var ctxTicketPriority = document.getElementById("ticketPriorityDistributionChart");
        var ticketPriorityDistributionData = JSON.parse(document.getElementById('ticket-priority-distribution-data').textContent);
        var priorityLabels = ticketPriorityDistributionData.labels;
        var priorityCounts = ticketPriorityDistributionData.counts;
        var priorityColors = ticketPriorityDistributionData.colors || ['#e74a3b', '#f6c23e', '#1cc88a']; // High, Medium, Low

        new Chart(ctxTicketPriority, {
            type: 'doughnut',
            data: {
                labels: priorityLabels,
                datasets: [{
                    data: priorityCounts,
                    backgroundColor: priorityColors,
                    hoverBackgroundColor: priorityColors,
                    hoverBorderColor: "rgba(234, 236, 244, 1)",
                }],
            },
            options: {
                maintainAspectRatio: false,
                plugins: {
                    tooltip: {
                        backgroundColor: "rgb(255,255,255)",
                        bodyColor: "#858796",
                        borderColor: '#dddfeb',
                        borderWidth: 1,
                        padding: { x: 15, y: 15 },
                        displayColors: false,
                        caretPadding: 10,
                    },
                    legend: { display: true, position: 'bottom' },
                },
                cutout: '80%',
            },
        });
    } catch (error) {
        console.error("Error initializing ticket priority distribution chart:", error);
    }
}

function initTicketsByAssigneeChart() {
    try {
        var ctxAssignee = document.getElementById("ticketsByAssigneeChart");
        var ticketsByAssigneeData = JSON.parse(document.getElementById('tickets-by-assignee-data').textContent);
        
        new Chart(ctxAssignee, {
            type: 'bar',
            data: {
                labels: ticketsByAssigneeData.labels,
                datasets: [{
                    label: "Tickets Assigned",
                    backgroundColor: "#4e73df",
                    hoverBackgroundColor: "#2e59d9",
                    borderColor: "#4e73df",
                    data: ticketsByAssigneeData.counts,
                }],
            },
            options: {
                maintainAspectRatio: false,
                layout: {
                    padding: { left: 10, right: 25, top: 25, bottom: 0 }
                },
                scales: {
                    x: {
                        grid: { display: false, drawBorder: false },
                        ticks: { maxTicksLimit: 6 }
                    },
                    y: {
                        ticks: {
                            min: 0,
                            maxTicksLimit: 5,
                            padding: 10,
                            callback: function(value, index, values) {
                                return number_format(value);
                            }
                        },
                        grid: {
                            color: "rgb(234, 236, 244)",
                            zeroLineColor: "rgb(234, 236, 244)",
                            drawBorder: false,
                            borderDash: [2],
                            zeroLineBorderDash: [2]
                        }
                    },
                },
                plugins: {
                    tooltip: {
                        backgroundColor: "rgb(255,255,255)",
                        bodyColor: "#858796",
                        titleMarginBottom: 10,
                        titleColor: '#6e707e',
                        titleFont: { weight: 'bold' },
                        borderColor: '#dddfeb',
                        borderWidth: 1,
                        padding: { x: 15, y: 15 },
                        displayColors: false,
                        intersect: false,
                        mode: 'index',
                        caretPadding: 10,
                        callbacks: {
                            label: function(context) {
                                var label = context.dataset.label || '';
                                if (label) {
                                    label += ': ';
                                }
                                label += number_format(context.raw);
                                return label;
                            }
                        }
                    }
                }
            }
        });
    } catch (error) {
        console.error("Error initializing tickets by assignee chart:", error);
    }
}


function number_format(number, decimals, dec_point, thousands_sep) {
    number = (number + '').replace(',', '').replace(' ', '');
    var n = !isFinite(+number) ? 0 : +number,
        prec = !isFinite(+decimals) ? 0 : Math.abs(decimals),
        sep = (typeof thousands_sep === 'undefined') ? ',' : thousands_sep,
        dec = (typeof dec_point === 'undefined') ? '.' : dec_point,
        s = '',
        toFixedFix = function(n, prec) {
            var k = Math.pow(10, prec);
            return '' + Math.round(n * k) / k;
        };
    s = (prec ? toFixedFix(n, prec) : '' + Math.round(n)).split('.');
    if (s[0].length > 3) {
        s[0] = s[0].replace(/\B(?=(?:\d{3})+(?!\d))/g, sep);
    }
    if ((s[1] || '').length < prec) {
        s[1] = s[1] || '';
        s[1] += new Array(prec - s[1].length + 1).join('0');
    }
    return s.join(dec);
}
