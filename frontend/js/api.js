class ApiService {
    constructor() {
        this.baseUrl = CONFIG.API_BASE_URL;
        this.token = localStorage.getItem('access_token');
    }

    getHeaders() {
        const headers = {
            'Content-Type': 'application/json'
        };
        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }
        return headers;
    }

    async login(username, password) {
        const formData = new URLSearchParams();
        formData.append('username', username);
        formData.append('password', password);

        const response = await fetch(`${this.baseUrl}/token`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded'
            },
            body: formData
        });

        if (!response.ok) {
            throw new Error('Invalid credentials');
        }

        const data = await response.json();
        this.token = data.access_token;
        localStorage.setItem('access_token', this.token);
        return data;
    }

    logout() {
        this.token = null;
        localStorage.removeItem('access_token');
    }

    async getWeather(city = 'Casablanca') {
        const response = await fetch(`${this.baseUrl}/api/data/weather?city=${city}`, {
            headers: this.getHeaders()
        });
        return response.json();
    }

    async getTraffic(lat = CONFIG.DEFAULT_LAT, lon = CONFIG.DEFAULT_LON) {
        const response = await fetch(`${this.baseUrl}/api/data/traffic?lat=${lat}&lon=${lon}`, {
            headers: this.getHeaders()
        });
        return response.json();
    }

    async getPollution(lat = CONFIG.DEFAULT_LAT, lon = CONFIG.DEFAULT_LON) {
        const response = await fetch(`${this.baseUrl}/api/data/pollution?lat=${lat}&lon=${lon}`, {
            headers: this.getHeaders()
        });
        return response.json();
    }

    async getTrafficStats() {
        const response = await fetch(`${this.baseUrl}/api/analytics/traffic-stats`, {
            headers: this.getHeaders()
        });
        return response.json();
    }

    async getWeatherStats() {
        const response = await fetch(`${this.baseUrl}/api/analytics/weather-stats`, {
            headers: this.getHeaders()
        });
        return response.json();
    }

    async getPollutionStats() {
        const response = await fetch(`${this.baseUrl}/api/analytics/pollution-stats`, {
            headers: this.getHeaders()
        });
        return response.json();
    }

    async getAlerts(limit = 10) {
        const response = await fetch(`${this.baseUrl}/api/analytics/alerts?limit=${limit}`, {
            headers: this.getHeaders()
        });
        return response.json();
    }

    async getTrafficPrediction() {
        const response = await fetch(`${this.baseUrl}/api/predictions/traffic`, {
            headers: this.getHeaders()
        });
        return response.json();
    }

    async getPollutionPrediction() {
        const response = await fetch(`${this.baseUrl}/api/predictions/pollution`, {
            headers: this.getHeaders()
        });
        return response.json();
    }

    async getAnomalies() {
        const response = await fetch(`${this.baseUrl}/api/predictions/anomalies`, {
            headers: this.getHeaders()
        });
        return response.json();
    }

    isAuthenticated() {
        return !!this.token;
    }
}

const api = new ApiService();