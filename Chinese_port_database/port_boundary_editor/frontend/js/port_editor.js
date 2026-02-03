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
            const response = await fetch(`${this.apiBaseUrl}/api/ports`);
            const data = await response.json();

            if (data.success) {
                this.ports = data.ports;
                return this.ports;
            }
            throw new Error('Failed to load ports');
        } catch (error) {
            console.error('Error loading ports:', error);
            throw error;
        }
    }

    async loadPort(locode) {
        try {
            const response = await fetch(`${this.apiBaseUrl}/api/port/${locode}`);
            const data = await response.json();

            if (data.success) {
                this.currentPort = locode;
                this.currentPortData = data.data;
                return data.data;
            }
            throw new Error(`Failed to load port ${locode}`);
        } catch (error) {
            console.error('Error loading port:', error);
            throw error;
        }
    }

    async savePortBoundary(locode, geojson) {
        try {
            const response = await fetch(`${this.apiBaseUrl}/api/port/${locode}/boundary`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ geojson })
            });

            const data = await response.json();

            if (data.success) {
                return data;
            }
            throw new Error(data.message || 'Failed to save boundary');
        } catch (error) {
            console.error('Error saving boundary:', error);
            throw error;
        }
    }

    async getStats() {
        try {
            const response = await fetch(`${this.apiBaseUrl}/api/stats`);
            const data = await response.json();

            if (data.success) {
                return data.stats;
            }
            throw new Error('Failed to load stats');
        } catch (error) {
            console.error('Error loading stats:', error);
            throw error;
        }
    }

    getPortInfo(locode) {
        return this.ports.find(p => p.locode === locode);
    }

    getCurrentPortFeature() {
        if (!this.currentPortData || !this.currentPortData.features) {
            return null;
        }
        return this.currentPortData.features[0];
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
