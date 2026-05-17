// API Configuration
const CONFIG = {
    API_BASE_URL: window.location.hostname === 'localhost'
        ? 'http://localhost:8000'
        : `${window.location.protocol}//${window.location.hostname}:8000`,
    WS_URL: window.location.hostname === 'localhost'
        ? 'ws://localhost:8000/ws'
        : `ws://${window.location.hostname}:8000/ws`,

    // Update intervals (ms)
    REFRESH_INTERVAL: 30000,
    CHART_UPDATE_INTERVAL: 5000,

    // Default city coordinates (Casablanca)
    DEFAULT_LAT: 33.5731,
    DEFAULT_LON: -7.5898,

    // Map settings
    MAP_ZOOM: 13,

    // Chart colors
    COLORS: {
        primary: '#3b82f6',
        secondary: '#10b981',
        warning: '#f59e0b',
        danger: '#ef4444',
        purple: '#8b5cf6',
        cyan: '#06b6d4'
    }
};

// Export for module usage
if (typeof module !== 'undefined' && module.exports) {
    module.exports = CONFIG;
}