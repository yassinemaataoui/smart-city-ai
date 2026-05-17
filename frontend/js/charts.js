class ChartManager {
    constructor() {
        this.charts = {};
        this.initCharts();
    }

    initCharts() {
        this.initTrafficChart();
        this.initPollutionChart();
    }

    initTrafficChart() {
        const ctx = document.getElementById('trafficChart').getContext('2d');

        this.charts.traffic = new Chart(ctx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Traffic Flow (%)',
                    data: [],
                    borderColor: CONFIG.COLORS.primary,
                    backgroundColor: 'rgba(59, 130, 246, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 3,
                    pointBackgroundColor: CONFIG.COLORS.primary
                }, {
                    label: 'Average Speed (km/h)',
                    data: [],
                    borderColor: CONFIG.COLORS.secondary,
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 3,
                    pointBackgroundColor: CONFIG.COLORS.secondary
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: {
                            color: '#94a3b8'
                        }
                    }
                },
                scales: {
                    x: {
                        grid: {
                            color: 'rgba(148, 163, 184, 0.1)'
                        },
                        ticks: {
                            color: '#94a3b8'
                        }
                    },
                    y: {
                        grid: {
                            color: 'rgba(148, 163, 184, 0.1)'
                        },
                        ticks: {
                            color: '#94a3b8'
                        }
                    }
                },
                interaction: {
                    intersect: false,
                    mode: 'index'
                }
            }
        });
    }

    initPollutionChart() {
        const ctx = document.getElementById('pollutionChart').getContext('2d');

        this.charts.pollution = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['PM2.5', 'PM10', 'NO₂', 'O₃', 'SO₂', 'CO'],
                datasets: [{
                    label: 'Current Levels',
                    data: [0, 0, 0, 0, 0, 0],
                    backgroundColor: [
                        CONFIG.COLORS.primary,
                        CONFIG.COLORS.secondary,
                        CONFIG.COLORS.warning,
                        CONFIG.COLORS.danger,
                        CONFIG.COLORS.purple,
                        CONFIG.COLORS.cyan
                    ],
                    borderRadius: 6,
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    x: {
                        grid: {
                            display: false
                        },
                        ticks: {
                            color: '#94a3b8'
                        }
                    },
                    y: {
                        grid: {
                            color: 'rgba(148, 163, 184, 0.1)'
                        },
                        ticks: {
                            color: '#94a3b8'
                        }
                    }
                }
            }
        });
    }

    updateTrafficChart(data) {
        const chart = this.charts.traffic;
        const now = new Date().toLocaleTimeString();

        // Keep only last 20 data points
        if (chart.data.labels.length >= 20) {
            chart.data.labels.shift();
            chart.data.datasets[0].data.shift();
            chart.data.datasets[1].data.shift();
        }

        chart.data.labels.push(now);
        chart.data.datasets[0].data.push(data.flow || 0);
        chart.data.datasets[1].data.push(data.average_speed || 0);

        chart.update('none');
    }

    updatePollutionChart(data) {
        const chart = this.charts.pollution;

        chart.data.datasets[0].data = [
            data.pm25 || 0,
            data.pm10 || 0,
            data.no2 || 0,
            data.o3 || 0,
            data.so2 || 0,
            data.co || 0
        ];

        chart.update();
    }

    destroy() {
        Object.values(this.charts).forEach(chart => chart.destroy());
    }
}

const chartManager = new ChartManager();