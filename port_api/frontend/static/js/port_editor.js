/**
 * PortEditor - Handles port loading, editing, and saving
 */
class PortEditor {
    constructor(apiBaseUrl) {
        this.apiBaseUrl = apiBaseUrl;
        this.currentPort = null;
        this.currentPortData = null;
        this.ports = [];
    }

    async loadPorts() {
        try {
            // Use geometry endpoint for efficient listing
            const response = await fetch(`${this.apiBaseUrl}/api/v0/ports/data/geometry?limit=5000`);
            if (!response.ok) throw new Error('Failed to load ports');

            const ports = await response.json();

            // Map to expected format
            this.ports = ports.map(p => ({
                ...p,
                locode: p.un_locode || p.port_id,
                name: p.port_name
            }));
            return this.ports;
        } catch (error) {
            console.error('Error loading ports:', error);
            throw error;
        }
    }

    async loadPort(portId) {
        try {
            const response = await fetch(`${this.apiBaseUrl}/api/v0/ports/${portId}`);
            if (!response.ok) throw new Error(`Failed to load port ${portId}`);

            const port = await response.json();

            this.currentPort = portId;

            // construct FeatureCollection from stored geojson or create empty
            let features = [];
            if (port.geojson && port.geojson.features) {
                features = port.geojson.features;
            } else if (port.geojson && port.geojson.type === 'FeatureCollection') {
                features = port.geojson.features;
            }

            this.currentPortData = {
                type: 'FeatureCollection',
                features: features
            };

            // Store full port info in currentPortData for access
            this.currentPortData.properties = port;

            return this.currentPortData;
        } catch (error) {
            console.error('Error loading port:', error);
            throw error;
        }
    }

    async savePortBoundary(portId, geojson) {
        try {
            const response = await fetch(`${this.apiBaseUrl}/api/v0/ports/${portId}/boundary`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    ...Auth.getHeaders()
                },
                body: JSON.stringify({ geojson })
            });

            if (!response.ok) {
                const err = await response.json();
                throw new Error(err.detail || 'Failed to save boundary');
            }

            const updatedPort = await response.json();
            return { success: true, data: updatedPort };
        } catch (error) {
            console.error('Error saving boundary:', error);
            throw error;
        }
    }

    async getStats() {
        try {
            const response = await fetch(`${this.apiBaseUrl}/api/v0/ports/data/statistics`);
            if (!response.ok) throw new Error('Failed to load stats');

            const stats = await response.json();
            // DB API returns { total_ports: ..., with_boundaries: ..., ... } directly
            return stats;
        } catch (error) {
            console.error('Error loading stats:', error);
            throw error;
        }
    }

    getPortInfo(locode) {
        // match by locode or port_id
        return this.ports.find(p => p.locode === locode || p.port_id === locode);
    }

    getCurrentPortFeature() {
        if (!this.currentPortData || !this.currentPortData.features) {
            return null;
        }
        // Return point feature if exists
        return this.currentPortData.features.find(f => f.geometry.type === 'Point');
    }

    mergeWithBoundary(drawnGeoJSON) {
        if (!this.currentPortData) {
            return null;
        }

        // Create a new FeatureCollection
        const mergedData = {
            type: 'FeatureCollection',
            features: []
        };

        // Add original port point
        const portFeature = this.getCurrentPortFeature();
        if (portFeature) {
            mergedData.features.push(portFeature);
        }

        // Add drawn features (boundaries, lines, etc.)
        if (drawnGeoJSON && drawnGeoJSON.features) {
            drawnGeoJSON.features.forEach(feature => {
                // Add metadata to boundary features
                if (!feature.properties) {
                    feature.properties = {};
                }
                feature.properties.feature_type = feature.geometry.type.toLowerCase();

                mergedData.features.push(feature);
            });
        }

        return mergedData;
    }
}
