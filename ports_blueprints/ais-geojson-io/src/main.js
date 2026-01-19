import { generateTrajectory } from './ais/generator.js';

// --- Global State ---
window.appState = {
    geoJsonData: {
        type: "FeatureCollection",
        features: []
    },
    layers: {},
    aisMode: false,
    selectedLayer: null
};

// --- Initialization ---
const map = L.map('map').setView([20.5937, 78.9629], 5);

// Check if online, otherwise use local if configured (defaulting to OSM for MVP, user can swap)
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '© OpenStreetMap'
}).addTo(map);

// Feature Group for Editable Layers
const drawnItems = new L.FeatureGroup();
map.addLayer(drawnItems);

// Initialize Draw Control
const drawControl = new L.Control.Draw({
    draw: {
        polyline: {
            shapeOptions: {
                color: '#3388ff',
                weight: 4
            }
        },
        polygon: true,
        rectangle: true,
        circle: false,
        marker: true
    },
    edit: {
        featureGroup: drawnItems
    }
});
map.addControl(drawControl);

// --- Event Handlers ---
map.on(L.Draw.Event.CREATED, function (e) {
    const layer = e.layer;
    drawnItems.addLayer(layer);
    updateGeoJSON();
    selectLayer(layer);
});

map.on(L.Draw.Event.EDITED, updateGeoJSON);
map.on(L.Draw.Event.DELETED, function () {
    updateGeoJSON();
    closeSidebar();
});

function updateGeoJSON() {
    const data = drawnItems.toGeoJSON();
    window.appState.geoJsonData = data;
}

function selectLayer(layer) {
    window.appState.selectedLayer = layer;
    const sidebar = document.getElementById('sidebar');
    const content = document.getElementById('sidebar-content');

    sidebar.classList.remove('-translate-x-full');

    const feature = layer.toGeoJSON();
    feature.properties = feature.properties || {};
    if (!feature.id) feature.id = Date.now();

    renderSidebarContent(feature, content);
}

function renderSidebarContent(feature, container) {
    let html = `
        <div class="mb-4">
            <h3 class="font-bold text-lg mb-2">Properties</h3>
            <div class="grid grid-cols-2 gap-2 text-sm text-gray-600 mb-2">
                <div>Type: <span class="font-mono">${feature.geometry.type}</span></div>
            </div>
    `;

    // AIS Generator Section
    if (feature.geometry.type === 'LineString') {
        const aisProps = feature.properties.aisSettings || { mmsi: 123456789, speed: 12.0, startTime: new Date().toISOString() };

        html += `
             <div class="bg-blue-50 p-3 rounded border border-blue-200 shadow-sm mt-4">
                <h4 class="text-blue-800 font-bold text-sm mb-2 flex items-center">
                    <span class="mr-1">🚢</span> AIS Trajectory Generator
                </h4>
                
                <label class="block text-xs font-semibold text-gray-700 mb-1">MMSI</label>
                <input type="number" id="ais-mmsi" value="${aisProps.mmsi}" class="w-full border rounded px-2 py-1 mb-2 text-sm">
                
                <label class="block text-xs font-semibold text-gray-700 mb-1">Speed (knots)</label>
                <input type="range" id="ais-speed-range" min="0" max="40" step="0.1" value="${aisProps.speed}" class="w-full mb-1">
                <div class="flex justify-between mb-2">
                    <input type="number" id="ais-speed-input" value="${aisProps.speed}" class="w-16 border rounded px-1 py-0.5 text-xs text-center">
                    <span class="text-xs text-gray-500">knots</span>
                </div>
                
                <label class="block text-xs font-semibold text-gray-700 mb-1">Start Time</label>
                <input type="datetime-local" id="ais-start-time" value="${aisProps.startTime.slice(0, 16)}" class="w-full border rounded px-2 py-1 mb-3 text-sm">
                
                <button id="btn-generate-ais" class="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 rounded transition-colors text-sm">
                    Generate Trajectory Points
                </button>

                <div id="ais-stats" class="mt-2 text-xs text-gray-600 hidden"></div>
             </div>
        `;
    }

    html += `</div>`;
    container.innerHTML = html;

    // Attach Listeners for AIS
    if (feature.geometry.type === 'LineString') {
        const speedRange = document.getElementById('ais-speed-range');
        const speedInput = document.getElementById('ais-speed-input');

        speedRange.addEventListener('input', (e) => speedInput.value = e.target.value);
        speedInput.addEventListener('input', (e) => speedRange.value = e.target.value);

        document.getElementById('btn-generate-ais').addEventListener('click', () => {
            const mmsi = parseInt(document.getElementById('ais-mmsi').value);
            const speed = parseFloat(speedInput.value);
            const startTime = document.getElementById('ais-start-time').value;

            // Save settings to feature properties
            const layer = window.appState.selectedLayer;
            const currentFeature = layer.toGeoJSON();
            currentFeature.properties.aisSettings = { mmsi, speed, startTime };

            // Generate
            try {
                const messages = generateTrajectory(currentFeature.geometry, {
                    mmsi,
                    speedKnots: speed,
                    startTime: new Date(startTime).toISOString(),
                    intervalSeconds: 60
                });

                // Save messages to feature
                currentFeature.properties.aisData = messages;

                // Update Layer Reference (Complex in Leaflet Draw, we just update the geojson repr)
                // For simplified logic, we just store it in the layer's feature property which Draw maintains references to?
                // Leaflet Draw layers are simple Leaflet layers. We can attach random props to them.
                layer.feature = currentFeature;

                // Feedback
                const stats = document.getElementById('ais-stats');
                stats.innerHTML = `Generated <b>${messages.length}</b> points.<br>Duration: ${(messages.length - 1)} mins.`;
                stats.classList.remove('hidden');

                visualizeAISPoints(messages);

            } catch (err) {
                alert("Error: " + err.message);
                console.error(err);
            }
        });
    }
}

function visualizeAISPoints(messages) {
    if (window.previewLayer) {
        map.removeLayer(window.previewLayer);
    }

    const points = messages.map(m => L.circleMarker([m.lat, m.lon], {
        radius: 3,
        color: 'red',
        fillColor: '#f03',
        fillOpacity: 0.5
    }));

    window.previewLayer = L.featureGroup(points).addTo(map);
}

function closeSidebar() {
    document.getElementById('sidebar').classList.add('-translate-x-full');
    window.appState.selectedLayer = null;
}

// --- Toolbar Actions ---
document.getElementById('tool-export').addEventListener('click', () => {
    const features = [];
    drawnItems.eachLayer(layer => {
        let f = layer.toGeoJSON();
        if (layer.feature && layer.feature.properties) {
            // Merge properties if updated
            f.properties = { ...f.properties, ...layer.feature.properties };
        }
        features.push(f);
    });

    const collection = { type: "FeatureCollection", features: features };

    const aisFeatures = features.filter(f => f.properties && f.properties.aisData);

    if (aisFeatures.length > 0 && confirm("AIS Data found. Export as CSV? (Cancel for GeoJSON)")) {
        let csvContent = "Timestamp,MMSI,Lat,Lon,SOG,COG,Heading\n";
        aisFeatures.forEach(f => {
            f.properties.aisData.forEach(msg => {
                csvContent += `${msg.timestamp},${msg.mmsi},${msg.lat},${msg.lon},${msg.sog},${msg.cog},${msg.heading}\n`;
            });
        });
        downloadFile(csvContent, 'ais_data.csv', 'text/csv');
    } else {
        downloadFile(JSON.stringify(collection, null, 2), 'map_data.geojson', 'application/json');
    }
});

document.getElementById('tool-import').addEventListener('click', () => {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.json,.geojson';
    input.onchange = e => {
        const file = e.target.files[0];
        const reader = new FileReader();
        reader.onload = readerEvent => {
            try {
                const content = JSON.parse(readerEvent.target.result);
                L.geoJSON(content, {
                    onEachFeature: function (feature, layer) {
                        drawnItems.addLayer(layer);
                        layer.feature = feature;
                    }
                });
                map.fitBounds(drawnItems.getBounds());
            } catch (err) {
                alert("Invalid GeoJSON file");
            }
        };
        reader.readAsText(file);
    };
    input.click();
});

document.getElementById('tool-ais-toggle').addEventListener('click', () => {
    window.appState.aisMode = !window.appState.aisMode;
    const btn = document.getElementById('tool-ais-toggle');
    if (window.appState.aisMode) {
        btn.classList.add('bg-blue-50', 'text-blue-700', 'border-blue-300');
        alert("AIS Mode Active: Draw a line to start generating tracks.");
    } else {
        btn.classList.remove('bg-blue-50', 'text-blue-700', 'border-blue-300');
    }
});

function downloadFile(content, filename, contentType) {
    const a = document.createElement('a');
    const file = new Blob([content], { type: contentType });
    a.href = URL.createObjectURL(file);
    a.download = filename;
    a.click();
}

document.getElementById('close-sidebar').addEventListener('click', closeSidebar);

console.log("AIS Editor (No-Build) Loaded");
