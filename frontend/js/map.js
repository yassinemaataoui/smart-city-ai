class MapManager {
    constructor() {
        this.map = null;
        this.markers = {};
        this.heatLayer = null;
        this.init();
    }

    init() {
        // Initialize Leaflet map
        this.map = L.map('cityMap').setView(
            [CONFIG.DEFAULT_LAT, CONFIG.DEFAULT_LON],
            CONFIG.MAP_ZOOM
        );

        // Add dark theme tile layer
        L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
            subdomains: 'abcd',
            maxZoom: 20
        }).addTo(this.map);

        // Add initial markers
        this.addCityMarkers();
    }

    addCityMarkers() {
        // Main city marker
        const mainMarker = L.marker([CONFIG.DEFAULT_LAT, CONFIG.DEFAULT_LON])
            .addTo(this.map)
            .bindPopup('<b>City Center</b><br>Monitoring active');

        this.markers['center'] = mainMarker;

        // Traffic monitoring points
        const trafficPoints = [
            { lat: 33.58, lon: -7.60, name: 'Highway A1', type: 'traffic' },
            { lat: 33.56, lon: -7.58, name: 'Downtown', type: 'traffic' },
            { lat: 33.57, lon: -7.62, name: 'Industrial Zone', type: 'pollution' },
            { lat: 33.59, lon: -7.57, name: 'Airport Road', type: 'traffic' }
        ];

        trafficPoints.forEach((point, index) => {
            const color = point.type === 'traffic' ? '#3b82f6' : '#10b981';
            const icon = L.divIcon({
                className: 'custom-marker',
                html: `<div style="background-color: ${color}; width: 12px; height: 12px; border-radius: 50%; border: 2px solid white; box-shadow: 0 0 10px ${color};"></div>`,
                iconSize: [12, 12],
                iconAnchor: [6, 6]
            });

            const marker = L.marker([point.lat, point.lon], { icon })
                .addTo(this.map)
                .bindPopup(`<b>${point.name}</b><br>Type: ${point.type}`);

            this.markers[`point_${index}`] = marker;
        });
    }

    updateTrafficMarker(id, lat, lon, flow, congestion) {
        let color = '#10b981'; // green
        if (congestion === 'heavy' || flow < 30) {
            color = '#ef4444'; // red
        } else if (congestion === 'moderate' || flow < 60) {
            color = '#f59e0b'; // yellow
        }

        const icon = L.divIcon({
            className: 'custom-marker',
            html: `<div style="background-color: ${color}; width: 16px; height: 16px; border-radius: 50%; border: 2px solid white; box-shadow: 0 0 15px ${color}; animation: pulse 2s infinite;"></div>`,
            iconSize: [16, 16],
            iconAnchor: [8, 8]
        });

        if (this.markers[id]) {
            this.markers[id].setLatLng([lat, lon]);
            this.markers[id].setIcon(icon);
        } else {
            this.markers[id] = L.marker([lat, lon], { icon })
                .addTo(this.map)
                .bindPopup(`Traffic Flow: ${flow}%<br>Congestion: ${congestion}`);
        }
    }

    addAlertMarker(lat, lon, alert) {
        const color = alert.severity === 'critical' ? '#ef4444' :
            alert.severity === 'high' ? '#f59e0b' : '#3b82f6';

        const icon = L.divIcon({
            className: 'alert-marker',
            html: `<div style="background-color: ${color}; width: 20px; height: 20px; border-radius: 50%; border: 3px solid white; box-shadow: 0 0 20px ${color}; display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 12px;">!</div>`,
            iconSize: [20, 20],
            iconAnchor: [10, 10]
        });

        const marker = L.marker([lat, lon], { icon })
            .addTo(this.map)
            .bindPopup(`<b style="color: ${color}">${alert.type.toUpperCase()}</b><br>${alert.message}`);

        // Remove after 5 minutes
        setTimeout(() => {
            this.map.removeLayer(marker);
        }, 300000);
    }

    setView(lat, lon, zoom = CONFIG.MAP_ZOOM) {
        this.map.setView([lat, lon], zoom);
    }

    destroy() {
        if (this.map) {
            this.map.remove();
        }
    }
}

const mapManager = new MapManager();