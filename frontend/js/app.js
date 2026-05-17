class SmartCityApp {
    constructor() {
        this.api = api;
        this.ws = wsService;
        this.charts = chartManager;
        this.map = mapManager;

        this.alerts = [];
        this.dataHistory = {
            traffic: [],
            weather: [],
            pollution: []
        };

        this.init();
    }

    init() {
        this.setupEventListeners();
        this.checkAuth();
    }

    setupEventListeners() {
        // Login form
        document.getElementById('loginForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleLogin();
        });

        // Logout
        document.getElementById('logoutBtn').addEventListener('click', () => {
            this.handleLogout();
        });

        // Refresh
        document.getElementById('refreshBtn').addEventListener('click', () => {
            this.refreshAllData();
        });

        // Clear alerts
        document.getElementById('clearAlerts').addEventListener('click', () => {
            this.clearAlerts();
        });

        // Chart period buttons
        document.querySelectorAll('.chart-controls .btn-sm').forEach(btn => {
            btn.addEventListener('click', (e) => {
                document.querySelectorAll('.chart-controls .btn-sm').forEach(b => b.classList.remove('active'));
                e.target.classList.add('active');
            });
        });
    }

    async checkAuth() {
        if (this.api.isAuthenticated()) {
            this.showDashboard();
        } else {
            this.showLogin();
        }
    }

    showLogin() {
        document.getElementById('loginModal').classList.remove('hidden');
        document.getElementById('dashboard').classList.add('hidden');
    }

    showDashboard() {
        document.getElementById('loginModal').classList.add('hidden');
        document.getElementById('dashboard').classList.remove('hidden');

        // Initialize WebSocket
        this.ws.connect();
        this.setupWebSocketListeners();

        // Load initial data
        this.refreshAllData();

        // Start periodic updates
        this.startPeriodicUpdates();
    }

    async handleLogin() {
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;
        const errorEl = document.getElementById('loginError');

        try {
            await this.api.login(username, password);
            errorEl.textContent = '';
            this.showDashboard();
        } catch (error) {
            errorEl.textContent = 'Invalid username or password';
        }
    }

    handleLogout() {
        this.api.logout();
        this.ws.disconnect();
        this.showLogin();
    }

    setupWebSocketListeners() {
        this.ws.on('all', (data) => {
            this.handleWebSocketMessage(data);
        });
    }

    handleWebSocketMessage(data) {
        switch (data.type) {
            case 'update':
                this.updateDashboard(data.data);
                break;
            case 'alerts_topic':
                this.addAlert(data.data);
                break;
            case 'prediction_topic':
                this.updatePredictions(data.data);
                break;
        }
    }

    async refreshAllData() {
        try {
            // Fetch all data in parallel
            const [weather, traffic, pollution, predictions] = await Promise.all([
                this.api.getWeather(),
                this.api.getTraffic(),
                this.api.getPollution(),
                this.api.getTrafficPrediction()
            ]);

            this.updateWeather(weather);
            this.updateTraffic(traffic);
            this.updatePollution(pollution);
            this.updatePredictions(predictions);

            // Update charts
            this.charts.updateTrafficChart(traffic);
            this.charts.updatePollutionChart(pollution);

            // Update map
            if (traffic.latitude && traffic.longitude) {
                this.map.updateTrafficMarker('current', traffic.latitude, traffic.longitude, traffic.flow, traffic.congestion_level);
            }

            // Update last update time
            document.getElementById('lastUpdate').textContent = `Last update: ${new Date().toLocaleTimeString()}`;

        } catch (error) {
            console.error('Error refreshing data:', error);
            this.showToast('Error loading data', 'error');
        }
    }

    updateDashboard(data) {
        if (data.weather) this.updateWeather(data.weather);
        if (data.traffic) {
            this.updateTraffic(data.traffic);
            this.charts.updateTrafficChart(data.traffic);
        }
        if (data.pollution) {
            this.updatePollution(data.pollution);
            this.charts.updatePollutionChart(data.pollution);
        }
        if (data.predictions) this.updatePredictions(data.predictions);
    }

    updateWeather(data) {
        document.getElementById('temperature').textContent = `${data.temperature?.toFixed(1) || '--'}°C`;
        document.getElementById('feelsLike').textContent = `${(data.temperature + 2)?.toFixed(1) || '--'}°C`;
        document.getElementById('humidity').textContent = `${data.humidity || '--'}%`;
        document.getElementById('windSpeed').textContent = `${data.wind_speed || '--'} km/h`;
        document.getElementById('pressure').textContent = `${data.pressure || '--'} hPa`;

        // Update trend
        const trendEl = document.getElementById('weatherTrend');
        if (data.temperature > 25) {
            trendEl.innerHTML = '<i class="fas fa-arrow-up"></i> Hot';
            trendEl.className = 'stat-trend up';
        } else if (data.temperature < 15) {
            trendEl.innerHTML = '<i class="fas fa-arrow-down"></i> Cold';
            trendEl.className = 'stat-trend down';
        } else {
            trendEl.innerHTML = '<i class="fas fa-minus"></i> Normal';
            trendEl.className = 'stat-trend';
        }
    }

    updateTraffic(data) {
        document.getElementById('trafficFlow').textContent = `${data.flow?.toFixed(0) || '--'}%`;

        const trendEl = document.getElementById('trafficTrend');
        if (data.flow < 30) {
            trendEl.innerHTML = '<i class="fas fa-arrow-down"></i> Heavy';
            trendEl.className = 'stat-trend down';
        } else if (data.flow > 70) {
            trendEl.innerHTML = '<i class="fas fa-arrow-up"></i> Light';
            trendEl.className = 'stat-trend up';
        } else {
            trendEl.innerHTML = '<i class="fas fa-minus"></i> Moderate';
            trendEl.className = 'stat-trend';
        }
    }

    updatePollution(data) {
        document.getElementById('aqiValue').textContent = data.aqi || '--';

        const statusEl = document.getElementById('aqiStatus');
        const status = data.status || 'Unknown';
        statusEl.textContent = status;

        // Color code AQI
        const aqi = data.aqi || 1;
        if (aqi <= 2) {
            statusEl.style.color = 'var(--accent-green)';
        } else if (aqi <= 3) {
            statusEl.style.color = 'var(--accent-yellow)';
        } else {
            statusEl.style.color = 'var(--accent-red)';
        }
    }

    updatePredictions(data) {
        if (data.traffic_prediction) {
            const pred = data.traffic_prediction.predictions?.next_1h || '--';
            document.getElementById('trafficPrediction').textContent = `${pred}%`;
            document.getElementById('trafficConfidence').style.width = `${(data.traffic_prediction.confidence || 0) * 100}%`;
        }

        if (data.pollution_prediction) {
            const pred = data.pollution_prediction.predictions?.next_1h || '--';
            document.getElementById('pollutionPrediction').textContent = `AQI ${pred}`;
            document.getElementById('pollutionConfidence').style.width = `${(data.pollution_prediction.confidence || 0) * 100}%`;
        }
    }

    addAlert(alert) {
        this.alerts.unshift(alert);
        if (this.alerts.length > 50) this.alerts.pop();

        this.renderAlerts();

        // Add marker on map if coordinates available
        if (alert.data?.latitude && alert.data?.longitude) {
            this.map.addAlertMarker(alert.data.latitude, alert.data.longitude, alert);
        }

        // Show toast
        this.showToast(alert.message, alert.severity === 'critical' ? 'error' : 'warning');

        // Update alert count
        document.getElementById('activeAlerts').textContent = this.alerts.length;

        const alertStatus = document.getElementById('alertStatus');
        const criticalCount = this.alerts.filter(a => a.severity === 'critical').length;
        if (criticalCount > 0) {
            alertStatus.textContent = `${criticalCount} Critical`;
            alertStatus.style.color = 'var(--accent-red)';
        } else {
            alertStatus.textContent = 'Active';
            alertStatus.style.color = 'var(--accent-yellow)';
        }
    }

    renderAlerts() {
        const container = document.getElementById('alertsList');

        if (this.alerts.length === 0) {
            container.innerHTML = `
                <div class="alert-empty">
                    <i class="fas fa-check-circle"></i>
                    <p>No active alerts</p>
                </div>
            `;
            return;
        }

        container.innerHTML = this.alerts.map(alert => `
            <div class="alert-item ${alert.severity}">
                <div class="alert-header">
                    <span class="alert-type">${alert.type}</span>
                    <div>
                        <span class="alert-time">${new Date(alert.timestamp).toLocaleTimeString()}</span>
                        <button class="alert-dismiss" onclick="app.dismissAlert('${alert.timestamp}')">
                            <i class="fas fa-times"></i>
                        </button>
                    </div>
                </div>
                <div class="alert-message">${alert.message}</div>
            </div>
        `).join('');
    }

    dismissAlert(timestamp) {
        this.alerts = this.alerts.filter(a => a.timestamp !== timestamp);
        this.renderAlerts();
        document.getElementById('activeAlerts').textContent = this.alerts.length;
    }

    clearAlerts() {
        this.alerts = [];
        this.renderAlerts();
        document.getElementById('activeAlerts').textContent = '0';
        document.getElementById('alertStatus').textContent = 'Normal';
        document.getElementById('alertStatus').style.color = 'var(--accent-green)';
    }

    showToast(message, type = 'info') {
        const container = document.querySelector('.toast-container') || this.createToastContainer();

        const toast = document.createElement('div');
        toast.className = `toast ${type}`;

        const icon = type === 'success' ? 'check-circle' :
            type === 'error' ? 'exclamation-circle' :
                type === 'warning' ? 'exclamation-triangle' : 'info-circle';

        toast.innerHTML = `<i class="fas fa-${icon}"></i> ${message}`;

        container.appendChild(toast);

        setTimeout(() => {
            toast.remove();
        }, 5000);
    }

    createToastContainer() {
        const container = document.createElement('div');
        container.className = 'toast-container';
        document.body.appendChild(container);
        return container;
    }

    startPeriodicUpdates() {
        // Refresh data every 30 seconds
        setInterval(() => {
            this.refreshAllData();
        }, CONFIG.REFRESH_INTERVAL);

        // Keep WebSocket alive
        setInterval(() => {
            this.ws.ping();
        }, 30000);
    }
}

// Initialize app
const app = new SmartCityApp();