class WebSocketService {
    constructor() {
        this.ws = null;
        this.reconnectInterval = 5000;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 10;
        this.listeners = new Map();
        this.isConnected = false;
    }

    connect() {
        try {
            this.ws = new WebSocket(CONFIG.WS_URL);

            this.ws.onopen = () => {
                console.log('WebSocket connected');
                this.isConnected = true;
                this.reconnectAttempts = 0;
                this.updateConnectionStatus(true);

                // Subscribe to channels
                this.send({
                    type: 'subscribe',
                    channels: ['traffic', 'weather', 'pollution', 'alerts', 'predictions']
                });
            };

            this.ws.onmessage = (event) => {
                const data = JSON.parse(event.data);
                this.handleMessage(data);
            };

            this.ws.onclose = () => {
                console.log('WebSocket disconnected');
                this.isConnected = false;
                this.updateConnectionStatus(false);
                this.reconnect();
            };

            this.ws.onerror = (error) => {
                console.error('WebSocket error:', error);
                this.isConnected = false;
                this.updateConnectionStatus(false);
            };

        } catch (error) {
            console.error('WebSocket connection error:', error);
            this.reconnect();
        }
    }

    reconnect() {
        if (this.reconnectAttempts < this.maxReconnectAttempts) {
            this.reconnectAttempts++;
            console.log(`Reconnecting... Attempt ${this.reconnectAttempts}`);
            setTimeout(() => this.connect(), this.reconnectInterval);
        }
    }

    disconnect() {
        if (this.ws) {
            this.ws.close();
        }
    }

    send(data) {
        if (this.ws && this.isConnected) {
            this.ws.send(JSON.stringify(data));
        }
    }

    handleMessage(data) {
        // Notify all listeners
        this.listeners.forEach((callback, type) => {
            if (type === 'all' || data.type === type) {
                callback(data);
            }
        });
    }

    on(type, callback) {
        this.listeners.set(type, callback);
    }

    off(type) {
        this.listeners.delete(type);
    }

    updateConnectionStatus(connected) {
        const statusEl = document.getElementById('connectionStatus');
        if (statusEl) {
            if (connected) {
                statusEl.innerHTML = '<i class="fas fa-wifi"></i> Connected';
                statusEl.classList.remove('disconnected');
            } else {
                statusEl.innerHTML = '<i class="fas fa-wifi"></i> Disconnected';
                statusEl.classList.add('disconnected');
            }
        }
    }

    ping() {
        this.send({ type: 'ping' });
    }
}

const wsService = new WebSocketService();