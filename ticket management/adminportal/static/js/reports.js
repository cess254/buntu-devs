// static/js/reports.js
document.addEventListener('DOMContentLoaded', function() {
    // Check if all required elements exist
    if (!document.getElementById("ticketTrendsChart") || 
        !document.getElementById("employeeDistributionChart") ||
        !document.getElementById("clientDistributionChart") ||
        !document.getElementById("ticketStatusDistributionChart")) {
        console.error("One or more chart elements not found");
        return;
    }

    // Check if all required data elements exist
    const dataElements = [
        'ticket-trends-data',
        'employee-distribution-data',
        'client-distribution-data',
        'ticket-status-distribution-data'
    ];
    
    for (const elementId of dataElements) {
        if (!document.getElementById(elementId)) {
            console.error(`Data element with ID ${elementId} not found`);
            return;
        }
    }

    // Initialize all charts
    initTicketTrendsChart();
    initEmployeeDistributionChart();
    initClientDistributionChart();
    initTicketStatusDistributionChart();
});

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
                    padding: {
                        left: 10,
                        right: 25,
                        top: 25,
                        bottom: 0
                    }
                },
                scales: {
                    x: {
                        type: 'category', // FIX: Changed from time: { unit: 'date' }
                        grid: {
                            display: false,
                            drawBorder: false
                        },
                        ticks: {
                            maxTicksLimit: 7
                        }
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
                        titleFont: {
                            weight: 'bold'
                        },
                        borderColor: '#dddfeb',
                        borderWidth: 1,
                        padding: { x: 15, y: 15 }, // FIX: Changed from xPadding/yPadding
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
        var employeeLabels = employeeDistributionData.map(item => item.status.charAt(0).toUpperCase() + item.status.slice(1));
        var employeeCounts = employeeDistributionData.map(item => item.count);
        var employeeColors = employeeDistributionData.map(item => {
            if (item.status === 'active') return '#1cc88a';
            if (item.status === 'inactive') return '#f6c23e';
            return '#858796';
        });

        new Chart(ctxEmployee, {
            type: 'doughnut',
            data: {
                labels: employeeLabels,
                datasets: [{
                    data: employeeCounts,
                    backgroundColor: employeeColors,
                    hoverBackgroundColor: employeeColors, // Using the same color for hover for Chart.js v3+ compatibility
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
                        padding: { x: 15, y: 15 }, // FIX: Changed from xPadding/yPadding
                        displayColors: false,
                        caretPadding: 10,
                    },
                    legend: {
                        display: false
                    },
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
        var clientLabels = clientDistributionData.map(item => item.status.charAt(0).toUpperCase() + item.status.slice(1));
        var clientCounts = clientDistributionData.map(item => item.count);
        var clientColors = clientDistributionData.map(item => {
            if (item.status === 'active') return '#36b9cc';
            if (item.status === 'inactive') return '#e74a3b';
            return '#858796';
        });

        new Chart(ctxClient, {
            type: 'doughnut',
            data: {
                labels: clientLabels,
                datasets: [{
                    data: clientCounts,
                    backgroundColor: clientColors,
                    hoverBackgroundColor: clientColors, // Using the same color for hover for Chart.js v3+ compatibility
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
                        padding: { x: 15, y: 15 }, // FIX: Changed from xPadding/yPadding
                        displayColors: false,
                        caretPadding: 10,
                    },
                    legend: {
                        display: false
                    },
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
        var ticketStatusLabels = ticketStatusDistributionData.map(item => item.status.split('_').map(word => word.charAt(0).toUpperCase() + word.status.slice(1)).join(' '));
        var ticketStatusCounts = ticketStatusDistributionData.map(item => item.count);
        var ticketStatusColors = ticketStatusDistributionData.map(item => {
            if (item.status === 'pending') return '#f6c23e';
            if (item.status === 'pending_approval') return '#36b9cc';
            if (item.status === 'completed') return '#1cc88a';
            if (item.status === 'rejected') return '#e74a3b';
            return '#858796';
        });

        new Chart(ctxTicketStatus, {
            type: 'doughnut',
            data: {
                labels: ticketStatusLabels,
                datasets: [{
                    data: ticketStatusCounts,
                    backgroundColor: ticketStatusColors,
                    hoverBackgroundColor: ticketStatusColors, // Using the same color for hover for Chart.js v3+ compatibility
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
                        padding: { x: 15, y: 15 }, // FIX: Changed from xPadding/yPadding
                        displayColors: false,
                        caretPadding: 10,
                    },
                    legend: {
                        display: false
                    },
                },
                cutout: '80%',
            },
        });
    } catch (error) {
        console.error("Error initializing ticket status distribution chart:", error);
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
