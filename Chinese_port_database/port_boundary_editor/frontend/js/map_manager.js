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
        this._addSearchControl(); // Add search features
        this._customizeDrawToolbar();

        // Add drawn items layer
        this.map.addLayer(this.drawnItems);

        return this.map;
    }

    _addSearchControl() {
        if (!L.Control.Geocoder) {
            console.warn('Leaflet Control Geocoder not loaded');
            return;
        }

        const geocoder = L.Control.geocoder({
            defaultMarkGeocode: false,
            position: 'topleft',
            placeholder: 'Search for places...',
            errorMessage: 'Nothing found.',
            geocoder: L.Control.Geocoder.nominatim({
                geocodingQueryParams: {
                    limit: 5
                }
            })
        })
            .on('markgeocode', (e) => {
                const bbox = e.geocode.bbox;
                const poly = L.polygon([
                    bbox.getSouthEast(),
                    bbox.getNorthEast(),
                    bbox.getNorthWest(),
                    bbox.getSouthWest()
                ]);

                this.map.fitBounds(poly.getBounds());

                // Optionally add a temporary marker
                const marker = L.marker(e.geocode.center)
                    .bindPopup(e.geocode.name)
                    .addTo(this.map)
                    .openPopup();

                // Remove marker on click so it doesn't clutter
                marker.on('click', () => {
                    this.map.removeLayer(marker);
                });
            })
            .addTo(this.map);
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

        // Esri World Imagery (Standard Satellite)
        this.layers.esriSatellite = L.tileLayer(
            'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
            {
                attribution: 'Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community'
            }
        );

        // CartoDB Dark Matter
        this.layers.darkMatter = L.tileLayer(
            'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png',
            {
                attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
                subdomains: 'abcd',
                maxZoom: 20
            }
        );

        // Add default layer
        this.layers.googleSatellite.addTo(this.map);

        // Layer control
        const baseMaps = {
            "🛰️ Google Satellite (English)": this.layers.googleSatellite,
            "🛰️ Esri Satellite (Standard)": this.layers.esriSatellite,
            "🗺️ Google Streets (English)": this.layers.googleStreets,
            "🌍 OpenStreetMap": this.layers.osm,
            "🌑 Dark Mode": this.layers.darkMatter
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
            this._setupFeaturePopup(layer);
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

    _customizeDrawToolbar() {
        // Use a slight delay to ensure Leaflet has rendered the bar
        setTimeout(() => {
            const iconMapping = {
                'leaflet-draw-draw-polyline': 'share-2',
                'leaflet-draw-draw-polygon': 'pentagon',
                'leaflet-draw-draw-rectangle': 'square',
                'leaflet-draw-draw-marker': 'map-pin',
                'leaflet-draw-edit-edit': 'edit-3',
                'leaflet-draw-edit-remove': 'trash-2'
            };

            Object.entries(iconMapping).forEach(([className, iconName]) => {
                const elements = document.querySelectorAll(`.${className}`);
                elements.forEach(el => {
                    el.innerHTML = `<i data-lucide="${iconName}" style="width: 15px; height: 15px; color: #475569;"></i>`;
                    el.style.display = 'flex';
                    el.style.alignItems = 'center';
                    el.style.justifyContent = 'center';
                    el.style.backgroundImage = 'none';
                    el.style.backgroundColor = 'white';
                });
            });

            if (window.lucide) {
                window.lucide.createIcons();
            }
        }, 100);
    }

    _setupFeaturePopup(layer) {
        const type = layer instanceof L.Polygon ? 'Boundary' :
            layer instanceof L.Polyline ? 'Line' : 'Point';

        const popupContent = document.createElement('div');
        popupContent.className = 'feature-popup';
        popupContent.innerHTML = `
            <div class="popup-header">
                <strong>${type} Feature</strong>
            </div>
            <div class="popup-actions">
                <button class="popup-btn delete-feat-btn">
                    <i data-lucide="trash-2"></i> Delete
                </button>
            </div>
        `;

        const deleteBtn = popupContent.querySelector('.delete-feat-btn');
        deleteBtn.onclick = () => {
            this.drawnItems.removeLayer(layer);
            this._onDrawingChanged();
        };

        layer.bindPopup(popupContent, { minWidth: 150 });

        layer.on('popupopen', () => {
            if (window.lucide) lucide.createIcons();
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

    loadPortMarker(coordinates, portName, shouldCenter = true) {
        // Clear existing port markers
        if (this.portMarker) {
            const [lon, lat] = coordinates;
            this.portMarker.setLatLng([lat, lon]);
            this.portMarker.setPopupContent(`<b>${portName}</b><br>Port Location`);
            if (shouldCenter) this.map.setView([lat, lon], 13);
            return;
        }

        if (!coordinates || coordinates.length !== 2) {
            console.warn('Invalid coordinates:', coordinates);
            return;
        }

        const [lon, lat] = coordinates;

        // Add port marker - make it draggable for easy repositioning
        this.portMarker = L.marker([lat, lon], {
            draggable: true,
            icon: L.icon({
                iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
                iconSize: [25, 41],
                iconAnchor: [12, 41],
                popupAnchor: [1, -34]
            })
        }).addTo(this.map);

        // Notify app when marker is moved
        this.portMarker.on('dragend', () => {
            const pos = this.portMarker.getLatLng();
            const event = new CustomEvent('portMarkerMoved', {
                detail: { lat: pos.lat, lon: pos.lng }
            });
            document.dispatchEvent(event);
        });

        this.portMarker.bindPopup(`<b>${portName}</b><br>Port Location`).openPopup();

        // Center map on port
        if (shouldCenter) this.map.setView([lat, lon], 13);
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
                    this._setupFeaturePopup(l);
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
