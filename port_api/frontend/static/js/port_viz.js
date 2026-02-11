/**
 * Port Database Visualization Logic
 */

class PortVisualizer {
    constructor() {
        this.map = null;
        this.layers = {};
        this.portMarkers = L.layerGroup();
        this.boundaryLayer = L.geoJSON(null, {
            style: {
                color: '#941115',
                weight: 3,
                fillOpacity: 0.2
            }
        });

        // Maritime layers with enhanced professional styling
        this.maritimeLayers = {
            straits: L.geoJSON(null, {
                style: { color: '#e74c3c', weight: 2.5, opacity: 0.8 },
                onEachFeature: (feature, layer) => this.bindMaritimePopup(feature, layer, 'Strait')
            }),
            coastlines: L.geoJSON(null, {
                style: { color: '#2c3e50', weight: 2, opacity: 0.9 },
                onEachFeature: (feature, layer) => this.bindMaritimePopup(feature, layer, 'Coastline')
            }),
            territorial: L.geoJSON(null, {
                style: { color: '#ff6b6b', fillOpacity: 0.35, weight: 1.5, opacity: 0.7 },
                onEachFeature: (feature, layer) => this.bindMaritimePopup(feature, layer, '12NM Territorial Sea')
            }),
            contiguous: L.geoJSON(null, {
                style: { color: '#1f77b4', fillOpacity: 0.3, weight: 1.5, opacity: 0.7 },
                onEachFeature: (feature, layer) => this.bindMaritimePopup(feature, layer, '24NM Contiguous Zone')
            }),
            eez: L.geoJSON(null, {
                style: { color: '#2ca02c', fillOpacity: 0.25, weight: 1.8, opacity: 0.7 },
                onEachFeature: (feature, layer) => this.bindMaritimePopup(feature, layer, 'Exclusive Economic Zone')
            }),
            fishing: L.geoJSON(null, {
                style: { color: '#ffa500', fillOpacity: 0.2, weight: 1.2, opacity: 0.6 },
                onEachFeature: (feature, layer) => this.bindMaritimePopup(feature, layer, 'FAO Fishing Area')
            })
        };
        this.maritimeLayersLoaded = {}; // Track what's been loaded

        // Base API URL
        this.apiBase = '/api/v0';

        this.init();
    }

    init() {
        this.initMap();
        this.initDrawControls();
        this.loadAllPorts();
        this.setupSearch();
        this.setupModalListeners();
        this.loadMaritimeStats(); // Fetch initial counts
    }

    setupModalListeners() {
        // Close modal on click outside content
        window.onclick = (event) => {
            const modal = document.getElementById('edit-modal');
            if (event.target == modal) {
                this.closeModal();
            }
        }
    }

    initDrawControls() {
        // FeatureGroup is to store editable layers
        this.drawnItems = new L.FeatureGroup();
        this.map.addLayer(this.drawnItems);

        // Initialize draw control (hidden initially)
        this.drawControl = new L.Control.Draw({
            edit: {
                featureGroup: this.drawnItems,
                remove: true
            },
            draw: {
                polygon: {
                    allowIntersection: false,
                    showArea: true
                },
                marker: false,
                circle: false,
                circlemarker: false,
                polyline: false,
                rectangle: false
            }
        });

        // Event listeners for draw
        this.map.on(L.Draw.Event.CREATED, (e) => {
            const layer = e.layer;
            this.drawnItems.clearLayers(); // Only one boundary allowed
            this.drawnItems.addLayer(layer);
        });
    }

    enableEditing() {
        if (!this.currentPort) return;

        this.isEditing = true;
        this.map.addControl(this.drawControl);

        // Move existing boundary to editable layer
        this.drawnItems.clearLayers();
        this.boundaryLayer.eachLayer((layer) => {
            // Clone the layer geometry to drawnItems
            if (layer.feature) {
                L.geoJSON(layer.feature).eachLayer((l) => {
                    this.drawnItems.addLayer(l);
                });
            } else {
                // Fallback if added via addData directly without feature wrapping
                const geojson = layer.toGeoJSON();
                L.geoJSON(geojson).eachLayer((l) => {
                    this.drawnItems.addLayer(l);
                });
            }
        });

        this.boundaryLayer.clearLayers(); // Hide read-only layer

        // Update UI
        this.showPortDetails(this.currentPort);
    }

    disableEditing() {
        this.isEditing = false;
        this.map.removeControl(this.drawControl);
        this.drawnItems.clearLayers();

        // Restore read-only view
        this.focusMapOnPort(this.currentPort);
        this.showPortDetails(this.currentPort);
    }

    async saveBoundary() {
        if (!this.currentPort) return;

        const layers = this.drawnItems.getLayers();
        if (layers.length === 0) {
            alert("No boundary to save!");
            return;
        }

        // Convert to GeoJSON FeatureCollection
        const geojson = this.drawnItems.toGeoJSON();

        try {
            const response = await fetch(`${this.apiBase}/ports/${this.currentPort.port_id}/boundary`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ geojson: geojson })
            });

            if (!response.ok) throw new Error("Failed to save boundary");

            const updatedPort = await response.json();
            alert("Boundary saved successfully!");

            // Refresh
            this.currentPort = updatedPort;
            this.disableEditing(); // This will re-render details and map

        } catch (error) {
            console.error("Save error:", error);
            alert("Error saving boundary: " + error.message);
        }
    }

    async selectPort(portId) {
        try {
            const res = await fetch(`${this.apiBase}/ports/${portId}`);
            if (!res.ok) throw new Error("Port not found");
            const port = await res.json();

            this.currentPort = port; // Store for editing
            this.isEditing = false; // Reset editing state

            this.showPortDetails(port);
            this.focusMapOnPort(port);

            switchTab('details');

        } catch (err) {
            console.error("Error selecting port", err);
            alert("Failed to load port details");
        }
    }

    showPortDetails(port) {
        const container = document.getElementById('details-content');

        // Check boundary status
        let boundaryStatus = "No Boundary Data";
        let hasBoundary = false;

        if (port.geojson && port.geojson.features) {
            const polygon = port.geojson.features.find(f =>
                f.geometry.type === 'Polygon' || f.geometry.type === 'MultiPolygon');
            if (polygon) {
                hasBoundary = true;
                boundaryStatus = "Boundary Available";
            }
        } else if (port.boundary_geom) {
            hasBoundary = true;
            boundaryStatus = "Boundary Available";
        }

        const safe = (v) => v || '-';

        // Edit Controls
        let controls = '';
        if (this.isEditing) {
            controls = `
                <div style="display:flex; gap:10px; margin-top:10px;">
                    <button onclick="portVizApp.saveBoundary()" class="btn btn-primary" style="background:green;">Save</button>
                    <button onclick="portVizApp.disableEditing()" class="btn btn-secondary">Cancel</button>
                </div>
             `;
        } else {
            controls = `
                <div style="margin-top:10px; display:flex; flex-direction:column; gap:8px;">
                     <button onclick="portVizApp.openModal('${port.port_id}')" class="btn btn-primary" style="width:100%;">
                        <i data-lucide="edit-3" style="width:14px; margin-right:5px;"></i> Edit Details
                     </button>
                     <button onclick="portVizApp.enableEditing()" class="btn btn-secondary" style="width:100%; border:1px solid #ccc;">
                        <i data-lucide="edit-2" style="width:14px; margin-right:5px;"></i> Edit Boundary
                     </button>
                </div>
             `;
        }

        let html = `
            <div class="detail-header">
                <div class="detail-title">${port.port_name}</div>
                <div class="detail-subtitle">${safe(port.also_known_as)}</div>
                <div style="margin-top:10px; display:flex; justify-content:space-between; align-items:center;">
                    <span class="badge ${hasBoundary ? 'badge-success' : 'badge-warning'}">${boundaryStatus}</span>
                </div>
                ${controls}
            </div>
            <div class="detail-grid">
                <div class="detail-field">
                    <div class="detail-label">UN/LOCODE</div>
                    <div class="detail-value">${safe(port.un_locode)}</div>
                </div>
                <div class="detail-field">
                    <div class="detail-label">Country</div>
                    <div class="detail-value">${safe(port.country)}</div>
                </div>
            </div>
        `;

        container.innerHTML = html;
        document.getElementById('details-tab').removeAttribute('disabled');
        lucide.createIcons();
    }

    focusMapOnPort(port) {
        if (this.isEditing) return; // Don't reset map if editing

        // Clear previous boundary
        this.boundaryLayer.clearLayers();

        let center = null;
        let boundary = null;

        if (port.geojson && port.geojson.features) {
            const point = port.geojson.features.find(f => f.geometry.type === 'Point');
            const poly = port.geojson.features.find(f =>
                f.geometry.type === 'Polygon' || f.geometry.type === 'MultiPolygon');

            if (point) center = point.geometry.coordinates; // [lon, lat]
            if (poly) boundary = poly;
        }

        if (!center && port.center_geom && port.center_geom.coordinates) {
            center = port.center_geom.coordinates;
        }
        if (!boundary && port.boundary_geom) {
            boundary = port.boundary_geom;
        }

        // 1. Center Map
        if (center) {
            const [lon, lat] = center;
            this.map.flyTo([lat, lon], 12, { duration: 1.5 });
        }

        // 2. Draw Boundary if exists
        if (boundary) {
            const layer = L.geoJSON(boundary, {
                style: {
                    color: '#941115',
                    weight: 3,
                    fillOpacity: 0.2
                },
                onEachFeature: (feature, layer) => {
                    layer.on('click', (e) => {
                        L.DomEvent.stopPropagation(e);
                        this.selectPort(port.port_id);
                        this.openModal(port.port_id);
                    });
                }
            });
            this.boundaryLayer.addLayer(layer);

            if (!center) {
                this.map.fitBounds(this.boundaryLayer.getBounds());
            }
        }
    }

    async openModal(portId) {
        try {
            const res = await fetch(`${this.apiBase}/ports/${portId}`);
            if (!res.ok) throw new Error("Port not found");
            const port = await res.json();
            this.currentPort = port;

            document.getElementById('modal-port-name').innerText = port.port_name;
            const table = document.getElementById('modal-table');
            table.innerHTML = '';

            const excludeFields = ['port_id', 'geojson', 'boundary_geom', 'center_geom', 'created_at', 'updated_at'];

            Object.keys(port).forEach(key => {
                if (!excludeFields.includes(key)) {
                    const row = document.createElement('tr');
                    const label = key.split('_').map(word => word.charAt(0).toUpperCase() + word.slice(1)).join(' ');

                    row.innerHTML = `
                        <th>${label}</th>
                        <td>
                            <input type="text" name="${key}" value="${port[key] || ''}" placeholder="Enter ${label}...">
                        </td>
                    `;
                    table.appendChild(row);
                }
            });

            document.getElementById('edit-modal').style.display = 'flex';
            lucide.createIcons();
        } catch (err) {
            console.error("Error opening modal", err);
            alert("Failed to load port details for editing");
        }
    }

    closeModal() {
        document.getElementById('edit-modal').style.display = 'none';
    }

    async saveMetadata() {
        if (!this.currentPort) return;

        const form = document.getElementById('edit-port-form');
        const formData = new FormData(form);
        const updateData = {};

        formData.forEach((value, key) => {
            updateData[key] = value || null;
        });

        try {
            const response = await fetch(`${this.apiBase}/ports/${this.currentPort.port_id}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(updateData)
            });

            if (!response.ok) throw new Error("Failed to save metadata");

            const updatedPort = await response.json();
            alert("Port metadata updated successfully!");

            this.currentPort = updatedPort;
            this.closeModal();
            this.showPortDetails(updatedPort);
            this.loadAllPorts();

        } catch (error) {
            console.error("Metadata save error:", error);
            alert("Error saving metadata: " + error.message);
        }
    }

    initMap() {
        this.map = L.map('viz-map', {
            center: [20.5937, 78.9629],
            zoom: 5,
            zoomControl: false
        });

        L.control.zoom({ position: 'topright' }).addTo(this.map);

        const googleSat = L.tileLayer('https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}&hl=en', {
            maxZoom: 20, attribution: 'Google'
        });

        const osm = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            maxZoom: 19, attribution: 'OSM'
        });

        const darkMatter = L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
            maxZoom: 20, attribution: 'CartoDB'
        });

        googleSat.addTo(this.map);

        const baseMaps = {
            "Satellite": googleSat,
            "OSM": osm,
            "Dark": darkMatter
        };

        const overlays = {
            "Ports": this.portMarkers,
            "Boundaries": this.boundaryLayer
        };

        L.control.layers(baseMaps, overlays).addTo(this.map);

        this.portMarkers.addTo(this.map);
        this.boundaryLayer.addTo(this.map);
    }

    async loadAllPorts() {
        try {
            const listContainer = document.getElementById('port-list-content');

            const response = await fetch(`${this.apiBase}/ports/data/geometry?limit=1000`);

            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

            const ports = await response.json();

            listContainer.innerHTML = '';
            ports.forEach(port => {
                const el = document.createElement('div');
                el.className = 'port-list-item';
                el.innerHTML = `
                    <div class="item-header">
                        <span class="item-name">${port.port_name || 'Unnamed'}</span>
                        <span class="item-locode">${port.un_locode || '-'}</span>
                    </div>
                    <div class="item-meta">
                        <span>${port.country || ''}</span>
                    </div>
                `;
                el.onclick = () => this.selectPort(port.port_id);
                listContainer.appendChild(el);
            });

            this.portMarkers.clearLayers();

            const icon = L.icon({
                iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
                iconSize: [25, 41],
                iconAnchor: [12, 41],
                popupAnchor: [1, -34]
            });

            ports.forEach(port => {
                if (port.center_geom && port.center_geom.coordinates) {
                    const lat = port.center_geom.coordinates[1];
                    const lon = port.center_geom.coordinates[0];

                    const marker = L.marker([lat, lon], { icon })
                        .bindPopup(`<b>${port.port_name}</b><br>${port.un_locode || ''}`);

                    marker.on('click', () => this.selectPort(port.port_id));
                    this.portMarkers.addLayer(marker);
                }
            });

            document.getElementById('port-count').innerText = ports.length;

        } catch (error) {
            console.error('Error loading ports:', error);
            document.getElementById('port-list-content').innerHTML =
                '<div style="padding:20px; color:red;">Error loading ports. Check console.</div>';
        }
    }

    setupSearch() {
        const input = document.getElementById('port-search');
        const suggestions = document.getElementById('suggestions');
        let debounceTimer;

        input.addEventListener('input', (e) => {
            clearTimeout(debounceTimer);
            const query = e.target.value.trim();

            if (query.length < 2) {
                suggestions.style.display = 'none';
                return;
            }

            debounceTimer = setTimeout(async () => {
                try {
                    const res = await fetch(`${this.apiBase}/ports/search/advanced?q=${encodeURIComponent(query)}&limit=5`);

                    if (!res.ok) throw new Error(`HTTP error! status: ${res.status}`);

                    const results = await res.json();

                    suggestions.innerHTML = '';
                    if (results.length > 0) {
                        suggestions.style.display = 'block';
                        results.forEach(port => {
                            const div = document.createElement('div');
                            div.className = 'suggestion-item';
                            div.innerHTML = `
                                <div class="suggestion-main">${port.port_name}</div>
                                <div class="suggestion-sub">${port.un_locode || ''} - ${port.country || ''}</div>
                            `;
                            div.onclick = () => {
                                input.value = port.port_name;
                                suggestions.style.display = 'none';
                                this.selectPort(port.port_id);
                            };
                            suggestions.appendChild(div);
                        });
                    } else {
                        suggestions.style.display = 'none';
                    }
                } catch (err) {
                    console.error("Search error", err);
                }
            }, 300);
        });

        document.addEventListener('click', (e) => {
            if (!input.contains(e.target) && !suggestions.contains(e.target)) {
                suggestions.style.display = 'none';
            }
        });
    }

    async toggleLayer(layerType, show) {
        if (show) {
            if (!this.maritimeLayersLoaded[layerType]) {
                await this.loadMaritimeLayer(layerType);
            }
            this.maritimeLayers[layerType].addTo(this.map);
        } else {
            this.map.removeLayer(this.maritimeLayers[layerType]);
        }
    }

    async loadMaritimeStats() {
        try {
            const response = await fetch(`${this.apiBase}/maritime-statistics`);
            if (!response.ok) throw new Error("Failed to load maritime statistics");
            const stats = await response.json();

            // Map internal layer types to statistics keys
            const keyMap = {
                'straits': 'total_straits',
                'coastlines': 'total_coastlines',
                'territorial': '12nm_territorial',
                'contiguous': '24nm_contiguous',
                'eez': 'eez',
                'fishing': 'fao_fishing'
            };

            Object.entries(keyMap).forEach(([layerType, statKey]) => {
                const count = stats.zones_by_type ? stats.zones_by_type[statKey] : null;
                const value = (layerType === 'straits' || layerType === 'coastlines') ? stats[statKey] : count;

                if (value !== undefined) {
                    const countEl = document.getElementById(`count-${layerType}`);
                    if (countEl) countEl.textContent = value;
                }
            });
            console.log("Maritime statistics loaded successfully", stats);
        } catch (error) {
            console.error("Error loading maritime statistics:", error);
        }
    }

    async loadMaritimeLayer(layerType) {
        try {
            let url, zoneType;

            switch (layerType) {
                case 'straits':
                    url = `${this.apiBase}/straits?limit=100`;
                    break;
                case 'coastlines':
                    url = `${this.apiBase}/coastlines`;
                    break;
                case 'territorial':
                    zoneType = '12nm_territorial';
                    url = `${this.apiBase}/maritime-zones?zone_type=${zoneType}&limit=500`;
                    break;
                case 'contiguous':
                    zoneType = '24nm_contiguous';
                    url = `${this.apiBase}/maritime-zones?zone_type=${zoneType}&limit=500`;
                    break;
                case 'eez':
                    zoneType = 'eez';
                    url = `${this.apiBase}/maritime-zones?zone_type=${zoneType}&limit=500`;
                    break;
                case 'fishing':
                    zoneType = 'fao_fishing';
                    url = `${this.apiBase}/maritime-zones?zone_type=${zoneType}&limit=500`;
                    break;
            }

            const response = await fetch(url);

            console.log(`[Maritime] ${layerType} - Response status: ${response.status}`);
            if (!response.ok) throw new Error(`Failed to load ${layerType}`);

            const data = await response.json();
            console.log(`[Maritime] ${layerType} - Received ${data.length} items`);

            data.forEach((item, idx) => {
                if (item.geojson) {
                    console.log(`[Maritime] ${layerType} - Adding item ${idx}, geojson type: ${item.geojson.type}`);
                    this.maritimeLayers[layerType].addData(item.geojson);
                } else {
                    console.warn(`[Maritime] ${layerType} - Item ${idx} has no geojson`);
                }
            });

            console.log(`[Maritime] ${layerType} - Total features in layer: ${this.maritimeLayers[layerType].getLayers().length}`);

            const countId = `count-${layerType}`;
            const countEl = document.getElementById(countId);
            if (countEl) {
                countEl.textContent = data.length;
            }

            this.maritimeLayersLoaded[layerType] = true;
            console.log(`Loaded ${data.length} ${layerType} features`);

        } catch (error) {
            console.error(`Error loading ${layerType}:`, error);

            const countId = `count-${layerType}`;
            const countEl = document.getElementById(countId);
            if (countEl) {
                countEl.textContent = 'Err';
                countEl.style.background = '#fee2e2';
                countEl.style.color = '#991b1b';
            }

            const checkbox = document.getElementById(`layer-${layerType}`);
            if (checkbox) checkbox.checked = false;
        }
    }

    bindMaritimePopup(feature, layer, type) {
        const props = feature.properties || {};
        let title = props.GEONAME || props.Port_Name || props.name || props.F_NAME || type;
        let color = '#333';

        if (type.includes('Territorial')) color = '#ff6b6b';
        else if (type.includes('Contiguous')) color = '#1f77b4';
        else if (type.includes('EEZ')) color = '#2ca02c';
        else if (type.includes('Fishing')) color = '#ffa500';
        else if (type.includes('Strait')) color = '#e74c3c';

        let popupContent = `
            <div style="font-family: 'Inter', sans-serif; font-size: 13px; width: 250px; padding: 5px;">
                <b style="color: ${color}; font-size: 15px;">${title}</b>
                <div style="font-size: 11px; color: #666; margin-bottom: 8px;">${type}</div>
                <hr style="margin: 8px 0; border: 0; border-top: 1px solid #eee;">
        `;

        if (props.TERRITORY1) popupContent += `<div><b>Territory:</b> ${props.TERRITORY1}</div>`;
        if (props.SOVEREIGN1) popupContent += `<div><b>Sovereign:</b> ${props.SOVEREIGN1}</div>`;
        if (props.AREA_KM2) popupContent += `<div><b>Area:</b> ${Number(props.AREA_KM2).toLocaleString()} km²</div>`;
        if (props.POL_TYPE) popupContent += `<div><b>Type:</b> ${props.POL_TYPE}</div>`;
        if (props.OCEAN) popupContent += `<div><b>Ocean:</b> ${props.OCEAN}</div>`;
        if (props.F_CODE) popupContent += `<div><b>FAO Code:</b> ${props.F_CODE}</div>`;
        if (props.region) popupContent += `<div><b>Region:</b> ${props.region}</div>`;

        popupContent += `
                <div style="margin-top: 10px; font-size: 10px; color: #999; text-align: right;">
                    Data: Deep Darshak Maritime System
                </div>
            </div>
        `;
        layer.bindPopup(popupContent, { maxWidth: 300 });
        layer.bindTooltip(title, { sticky: true, opacity: 0.9 });
    }
}

// Initialize
const portVizApp = new PortVisualizer();
