/**
 * MapManager - Handles map initialization and layer management
 */
class MapManager {
    constructor(mapElementId) {
        this.map = null;
        this.mapElementId = mapElementId;
        this.layers = {};
        this.drawnItems = new L.FeatureGroup();
        this.drawControl = null;
    }

    initialize() {
        // Initialize map
        this.map = L.map(this.mapElementId, {
            center: [35.8617, 104.1954], // Center of China
            zoom: 5,
            zoomControl: true
        });

        // Add layer control
        this._addBaseLayers();
        this._addDrawingControls();

        // Add drawn items layer
        this.map.addLayer(this.drawnItems);

        return this.map;
    }

    _addBaseLayers() {
        // Google Satellite (English) - Primary layer for Chinese locations
        this.layers.googleSatellite = L.tileLayer(
            'https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}&hl=en',
            {
                maxZoom: 20,
                attribution: 'Google Maps'
            }
        );

        // OpenStreetMap - Fallback
        this.layers.osm = L.tileLayer(
            'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
            {
                maxZoom: 19,
                attribution: '© OpenStreetMap contributors'
            }
        );

        // Google Streets (English)
        this.layers.googleStreets = L.tileLayer(
            'https://mt1.google.com/vt/lyrs=m&x={x}&y={y}&z={z}&hl=en',
            {
                maxZoom: 20,
                attribution: 'Google Maps'
            }
        );

        // Add default layer
        this.layers.googleSatellite.addTo(this.map);

        // Layer control
        const baseMaps = {
            "🛰️ Google Satellite (English)": this.layers.googleSatellite,
            "🗺️ Google Streets (English)": this.layers.googleStreets,
            "🌍 OpenStreetMap": this.layers.osm
        };

        L.control.layers(baseMaps).addTo(this.map);
    }

    _addDrawingControls() {
        // Drawing options
        this.drawControl = new L.Control.Draw({
            position: 'topright',
            draw: {
                polygon: {
                    allowIntersection: false,
                    showArea: true,
                    shapeOptions: {
                        color: '#941115', // Crimson primary
                        weight: 3,
                        fillOpacity: 0.25
                    }
                },
                polyline: {
                    shapeOptions: {
                        color: '#f59e0b', // Amber/Gold
                        weight: 4
                    }
                },
                rectangle: {
                    shapeOptions: {
                        color: '#941115',
                        weight: 3,
                        fillOpacity: 0.15
                    }
                },
                circle: false,
                circlemarker: false,
                marker: {
                    icon: L.icon({
                        iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
                        iconSize: [25, 41],
                        iconAnchor: [12, 41]
                    })
                }
            },
            edit: {
                featureGroup: this.drawnItems,
                remove: true
            }
        });

        this.map.addControl(this.drawControl);

        // Drawing event handlers
        this.map.on(L.Draw.Event.CREATED, (e) => {
            const layer = e.layer;
            this.drawnItems.addLayer(layer);
            this._onDrawingChanged();
        });

        this.map.on(L.Draw.Event.EDITED, () => {
            this._onDrawingChanged();
        });

        this.map.on(L.Draw.Event.DELETED, () => {
            this._onDrawingChanged();
        });
    }

    _onDrawingChanged() {
        // Trigger custom event
        const event = new CustomEvent('drawingChanged', {
            detail: {
                hasDrawings: this.drawnItems.getLayers().length > 0
            }
        });
        document.dispatchEvent(event);
    }

    loadPortMarker(coordinates, portName) {
        // Clear existing port markers
        this.clearPortMarker();

        if (!coordinates || coordinates.length !== 2) {
            console.warn('Invalid coordinates:', coordinates);
            return;
        }

        const [lon, lat] = coordinates;

        // Add port marker
        this.portMarker = L.marker([lat, lon], {
            icon: L.icon({
                iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
                iconSize: [25, 41],
                iconAnchor: [12, 41],
                popupAnchor: [1, -34]
            })
        }).addTo(this.map);

        this.portMarker.bindPopup(`<b>${portName}</b><br>Port Location`).openPopup();

        // Center map on port
        this.map.setView([lat, lon], 13);
    }

    clearPortMarker() {
        if (this.portMarker) {
            this.map.removeLayer(this.portMarker);
            this.portMarker = null;
        }
    }

    loadGeoJSON(geojson) {
        // Clear existing drawings
        this.drawnItems.clearLayers();

        if (!geojson || !geojson.features) {
            return;
        }

        // Load features
        geojson.features.forEach(feature => {
            const layer = L.geoJSON(feature, {
                style: (feature) => {
                    // Style based on geometry type
                    if (feature.geometry.type === 'Polygon') {
                        return {
                            color: '#941115',
                            weight: 3,
                            fillOpacity: 0.25,
                            dashArray: '5, 5'
                        };
                    } else if (feature.geometry.type === 'LineString') {
                        return {
                            color: '#f59e0b',
                            weight: 4
                        };
                    }
                    return {};
                }
            });

            layer.eachLayer((l) => {
                // Skip the port point marker
                if (feature.geometry.type !== 'Point') {
                    this.drawnItems.addLayer(l);
                }
            });
        });

        this._onDrawingChanged();
    }

    getDrawnGeoJSON() {
        return this.drawnItems.toGeoJSON();
    }

    clearDrawings() {
        this.drawnItems.clearLayers();
        this._onDrawingChanged();
    }
}
