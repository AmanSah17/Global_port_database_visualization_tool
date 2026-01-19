import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import 'leaflet-draw/dist/leaflet.draw.css';
import 'leaflet-draw';

import { baseLayers } from './map/layers.js';
import { simpleStyle, pointToLayer } from './map/style.js';
import { setupDragDrop } from './map/interactions.js';
import { generateTrajectory } from './ais/generator.js';

import './styles.css';

// Fix Leaflet Default Icon path issues in bundlers
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
    iconRetinaUrl: 'https://unpkg.com/leaflet@1.7.1/dist/images/marker-icon-2x.png',
    iconUrl: 'https://unpkg.com/leaflet@1.7.1/dist/images/marker-icon.png',
    shadowUrl: 'https://unpkg.com/leaflet@1.7.1/dist/images/marker-shadow.png',
});

// --- State ---
window.appState = {
    geoJsonData: { type: "FeatureCollection", features: [] },
    aisMode: false,
    selectedLayer: null
};

// --- Map Init ---
const map = L.map('map', {
    layers: [baseLayers["Standard"]] // Default layer
}).setView([20.5937, 78.9629], 5);

L.control.layers(baseLayers).addTo(map);

// --- Draw Controls ---
const drawnItems = new L.FeatureGroup();
map.addLayer(drawnItems);

const drawControl = new L.Control.Draw({
    draw: {
        polyline: {
            shapeOptions: { color: '#555555', weight: 4 },
            metric: true
        },
        polygon: {
            allowIntersection: false,
            showArea: true,
            shapeOptions: { color: '#555555' }
        },
        rectangle: {
            shapeOptions: { color: '#555555' }
        },
        circle: true, // User requested circles (converted to polygon logic usually, or kept as circle)
        marker: true
    },
    edit: {
        featureGroup: drawnItems
    }
});
map.addControl(drawControl);

// --- Events ---
map.on(L.Draw.Event.CREATED, function (e) {
    const layer = e.layer;

    // Apply default style props if new
    const feature = layer.toGeoJSON();
    feature.properties = feature.properties || {};

    // Add to map
    drawnItems.addLayer(layer);

    // Select for editing
    selectLayer(layer);
});

map.on(L.Draw.Event.EDITED, () => updateGeoJSON());
map.on(L.Draw.Event.DELETED, () => {
    updateGeoJSON();
    closeSidebar();
});


// --- Feature Interactions ---
function selectLayer(layer) {
    window.appState.selectedLayer = layer;

    // Style selection (simple highlight)
    // drawnItems.setStyle({ opacity: 0.5 }); // Reset others? Warning: expensive.
    // layer.setStyle({ opacity: 1, weight: 5 }); 

    const feature = layer.toGeoJSON();
    // Preserve runtime props
    if (layer.feature && layer.feature.properties) {
        feature.properties = { ...feature.properties, ...layer.feature.properties };
    }

    renderSidebar(feature);
    document.getElementById('sidebar').classList.remove('-translate-x-full');
}


function renderSidebar(feature) {
    const container = document.getElementById('sidebar-content');
    const props = feature.properties || {};

    let html = `
        <h3 class="font-bold text-lg mb-2">Properties</h3>
        <div class="mb-4 text-xs text-gray-500">Geometry: ${feature.geometry.type}</div>
    `;

    // Property Table
    html += `<div class="space-y-2 mb-4">`;
    Object.keys(props).forEach(key => {
        if (key === 'aisData' || key === 'aisSettings') return; // Skip internal objects
        html += `
            <div class="flex flex-col">
                <label class="text-xs font-semibold text-gray-700">${key}</label>
                <input type="text" data-key="${key}" value="${props[key]}" class="prop-input border rounded px-2 py-1 text-sm">
            </div>
        `;
    });
    // Add new property
    html += `
        <div class="mt-2 border-t pt-2">
            <label class="text-xs text-blue-600 cursor-pointer">+ Add Property</label>
            <div class="flex gap-1 mt-1">
                <input type="text" id="new-prop-key" placeholder="Key" class="border rounded px-2 py-1 w-1/2 text-sm">
                <input type="text" id="new-prop-val" placeholder="Value" class="border rounded px-2 py-1 w-1/2 text-sm">
                <button id="btn-add-prop" class="bg-blue-500 text-white px-2 rounded">+</button>
            </div>
        </div>
    </div>`;

    // Style Editor (Simplestyle)
    html += `
        <div class="border-t pt-2 mb-4">
            <h4 class="font-bold text-sm mb-2">Style</h4>
            <div class="grid grid-cols-2 gap-2">
                <div>
                     <label class="text-xs">Stroke</label>
                     <input type="color" data-key="stroke" value="${props.stroke || '#555555'}" class="style-input w-full h-8">
                </div>
                <div>
                     <label class="text-xs">Fill</label>
                     <input type="color" data-key="fill" value="${props.fill || '#555555'}" class="style-input w-full h-8">
                </div>
                <div>
                     <label class="text-xs">Stroke Width</label>
                     <input type="number" data-key="stroke-width" value="${props['stroke-width'] || 2}" class="style-input w-full border rounded">
                </div>
                <div>
                     <label class="text-xs">Opacity</label>
                     <input type="number" step="0.1" max="1" data-key="fill-opacity" value="${props['fill-opacity'] || 0.5}" class="style-input w-full border rounded">
                </div>
            </div>
        </div>
    `;

    // AIS Generator Section
    if (feature.geometry.type === 'LineString') {
        const aisProps = props.aisSettings || { mmsi: 123456789, speed: 12.0 };
        html += `
           <div class="bg-blue-50 p-3 rounded border border-blue-200 mt-4">
              <h4 class="text-blue-800 font-bold text-sm mb-2">My AIS Simulator</h4>
              <div class="space-y-2">
                  <input type="number" id="ais-mmsi" value="${aisProps.mmsi}" placeholder="MMSI" class="w-full border p-1 text-sm rounded">
                  <input type="number" id="ais-speed" value="${aisProps.speed}" placeholder="Speed (knots)" class="w-full border p-1 text-sm rounded">
                  <button id="btn-gen-ais" class="w-full bg-blue-600 text-white py-1 rounded text-sm">Generate Track</button>
              </div>
              <div id="ais-feedback" class="mt-2 text-xs text-gray-600"></div>
           </div>
         `;
    }

    container.innerHTML = html;
    attachSidebarEvents();
}

function attachSidebarEvents() {
    // Property Inputs
    document.querySelectorAll('.prop-input').forEach(input => {
        input.addEventListener('change', e => {
            const key = e.target.dataset.key;
            const val = e.target.value;
            updateFeatureProperty(key, val);
        });
    });

    // Style Inputs
    document.querySelectorAll('.style-input').forEach(input => {
        input.addEventListener('change', e => {
            const key = e.target.dataset.key;
            const val = e.target.value;
            updateFeatureProperty(key, val);

            // Re-apply style to layer
            const layer = window.appState.selectedLayer;
            if (layer && layer.setStyle) {
                // Mapping simple style to leaflet style
                const style = {};
                if (key === 'stroke') style.color = val;
                if (key === 'fill') style.fillColor = val;
                if (key === 'stroke-width') style.weight = parseFloat(val);
                if (key === 'fill-opacity') style.fillOpacity = parseFloat(val);
                layer.setStyle(style);
            }
        });
    });

    // Add Property
    const btnAdd = document.getElementById('btn-add-prop');
    if (btnAdd) {
        btnAdd.addEventListener('click', () => {
            const key = document.getElementById('new-prop-key').value;
            const val = document.getElementById('new-prop-val').value;
            if (key) {
                updateFeatureProperty(key, val);
                renderSidebar(window.appState.selectedLayer.toGeoJSON()); // Re-render
            }
        });
    }

    // AIS Gen
    const btnAis = document.getElementById('btn-gen-ais');
    if (btnAis) {
        btnAis.addEventListener('click', () => {
            const mmsi = parseInt(document.getElementById('ais-mmsi').value);
            const speed = parseFloat(document.getElementById('ais-speed').value);

            const feature = window.appState.selectedLayer.toGeoJSON();
            // Store Settings
            updateFeatureProperty('aisSettings', { mmsi, speed });

            // Generate
            const messages = generateTrajectory(feature.geometry, {
                mmsi,
                speedKnots: speed,
                startTime: new Date().toISOString()
            });

            updateFeatureProperty('aisData', messages);
            document.getElementById('ais-feedback').innerText = `Generated ${messages.length} points!`;
        });
    }
}

function updateFeatureProperty(key, value) {
    const layer = window.appState.selectedLayer;
    if (!layer) return;

    // We store props on the layer.feature object to persist them
    if (!layer.feature) layer.feature = layer.toGeoJSON();
    layer.feature.properties = layer.feature.properties || {};
    layer.feature.properties[key] = value;
}

function updateGeoJSON() {
    const data = drawnItems.toGeoJSON();
    // Re-merge with stored features to keep properties that might be lost if we typically just rely on toGeoJSON()
    // Leaflet's toGeoJSON creates *new* objects. We should iterate drawnItems and get their .feature.properties
    drawnItems.eachLayer(layer => {
        if (layer.feature && layer.feature.properties) {
            // Find the corresponding feature in data
            // (Matching by geometry is hard, matching by ID is better)
            // Ideally we assign IDs.
        }
    });
    // Simplified: we trust the layer state we maintain.
}

function closeSidebar() {
    document.getElementById('sidebar').classList.add('-translate-x-full');
    window.appState.selectedLayer = null;
}
document.getElementById('close-sidebar').addEventListener('click', closeSidebar);


// --- Setup Drag Drop ---
setupDragDrop(map, drawnItems, (layer) => {
    // On load, apply style
    const feature = layer.toGeoJSON();
    const style = simpleStyle(feature);
    if (layer.setStyle) layer.setStyle(style);
});

// --- Export ---
document.getElementById('tool-export').addEventListener('click', () => {
    const features = [];
    drawnItems.eachLayer(layer => {
        const json = layer.toGeoJSON();
        if (layer.feature && layer.feature.properties) {
            json.properties = { ...json.properties, ...layer.feature.properties };
        }
        features.push(json);
    });
    const col = { type: "FeatureCollection", features: features };

    // Naive AIS check
    const hasAis = features.some(f => f.properties && f.properties.aisData);
    if (hasAis && confirm("Export as CSV (AIS Data)?")) {
        // CSV logic similar to before
        let csv = "Timestamp,MMSI,Lat,Lon,SOG,COG\n";
        features.filter(f => f.properties && f.properties.aisData).forEach(f => {
            f.properties.aisData.forEach(m => {
                csv += `${m.timestamp},${m.mmsi},${m.lat},${m.lon},${m.sog},${m.cog}\n`;
            });
        });
        download(csv, 'ais_data.csv', 'text/csv');
    } else {
        download(JSON.stringify(col, null, 2), 'map_data.geojson', 'application/json');
    }
});

function download(content, name, type) {
    const a = document.createElement('a');
    const file = new Blob([content], { type });
    a.href = URL.createObjectURL(file);
    a.download = name;
    a.click();
}

console.log("AIS Editor (NPM Build) Loaded");
