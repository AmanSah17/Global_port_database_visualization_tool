/**
 * Port Intelligence - Main Application Logic
 * Crimson Energy: Deep Darshak Port Boundary Editor
 */

const mapManager = new MapManager('map');
const portEditor = new PortEditor('http://localhost:8000');

// UI Components
const portSelect = document.getElementById('port-select');
const saveBtn = document.getElementById('save-btn');
const clearBtn = document.getElementById('clear-btn');
const statusToast = document.getElementById('status-toast');
const portInfoPanel = document.getElementById('port-info');
const jsonEditor = document.getElementById('json-editor');
const charCount = document.getElementById('char-count');
const portSearch = document.getElementById('port-search');
const copyBtn = document.getElementById('copy-btn');
const nextPendingBtn = document.getElementById('next-pending-btn');
const downloadBtn = document.getElementById('download-btn');
const toggleJsonBtn = document.getElementById('toggle-json-btn');
const jsonPanel = document.querySelector('.json-panel');
const infoLat = document.getElementById('info-lat');
const infoLon = document.getElementById('info-lon');
const applyJsonBtn = document.getElementById('apply-json-btn');
const saveJsonBtn = document.getElementById('save-json-btn');

let allPorts = []; // Cache for searching

// Initialize
async function initializeApp() {
    try {
        mapManager.initialize();
        showStatus('Establishing connection to Port Registry...', 'info');

        const ports = await portEditor.loadPorts();
        allPorts = ports; // Cache for search
        populatePortSelect(ports);
        await updateStats();

        showStatus(`Deep Darshak Online: ${ports.length} ports indexed`, 'success');
        setTimeout(() => hideStatus(), 3000);

        // Initial empty JSON state
        updateJSONView();
    } catch (error) {
        showStatus('System Warning: ' + error.message, 'error');
    }
}

function populatePortSelect(ports) {
    portSelect.innerHTML = '<option value="">-- Active Registry Database --</option>';
    ports.forEach(port => {
        const option = document.createElement('option');
        option.value = port.port_id; // Use DB ID
        let displayText = `${port.name} [${port.un_locode || port.locode || '-'}]`;

        if (port.has_boundary) {
            displayText += ' • Verified';
        }

        // Mark ports without coordinates
        if (port.has_coordinates === false) {
            displayText += ' ⚠ No Coords';
            option.style.color = '#94a3b8'; // Gray out
            option.title = 'This port does not have coordinate data';
        }

        option.textContent = displayText;
        portSelect.appendChild(option);
    });
}

async function updateStats() {
    try {
        const stats = await portEditor.getStats();
        document.getElementById('total-ports').textContent = stats.total_ports;
        document.getElementById('with-boundaries').textContent = stats.with_boundaries;
        document.getElementById('progress').textContent = `${stats.completion_percentage}%`;
    } catch (e) { console.error('Stats Update Fail', e); }
}

function updateJSONView() {
    // Current drawn objects + port point
    const drawnGeoJSON = mapManager.getDrawnGeoJSON();
    const merged = portEditor.mergeWithBoundary(drawnGeoJSON);

    if (merged) {
        const jsonStr = JSON.stringify(merged, null, 2);
        jsonEditor.value = jsonStr;
        charCount.textContent = `${jsonStr.length} characters`;
    } else {
        jsonEditor.value = '{ "type": "FeatureCollection", "features": [] }';
        charCount.textContent = '0 characters';
    }
}

// Event: Port Selection
portSelect.addEventListener('change', async (e) => {
    const locode = e.target.value;
    if (!locode) {
        portInfoPanel.style.display = 'none';
        mapManager.clearPortMarker();
        mapManager.clearDrawings();
        updateJSONView();
        return;
    }

    try {
        showStatus('Fetching Intelligence Data...', 'info');
        const portData = await portEditor.loadPort(locode);
        const info = portEditor.getPortInfo(locode);

        // Validate port data structure
        // Validate port data structure
        if (!portData || !portData.features || portData.features.length === 0) {
            showStatus('Notice: Port data missing. Use Editor to add.', 'warning');

            // Allow editing even if empty
            portInfoPanel.style.display = 'block';

            // Clear map but keep context
            mapManager.clearPortMarker();
            mapManager.clearDrawings();

            // Initialize empty state for editing
            portEditor.currentPortData = { type: 'FeatureCollection', features: [] };
            updateJSONView();

            // Skip renderPortDetails for now as it expects features
            return;
        }

        renderPortDetails(info, portData);

        const feature = portEditor.getCurrentPortFeature();
        if (feature?.geometry?.coordinates) {
            mapManager.loadPortMarker(feature.geometry.coordinates, info.name);
        } else {
            showStatus('Warning: Port coordinates not available', 'warning');
        }

        mapManager.loadGeoJSON(portData);
        updateJSONView();

        showStatus('Data Environment Synchronized', 'success');
        setTimeout(() => hideStatus(), 2000);
    } catch (error) {
        console.error('Port loading error:', error);

        // Parse error message if it's from the API
        let errorMessage = error.message;
        if (error.message && error.message.includes('does not have coordinate data')) {
            errorMessage = 'This port does not have coordinate data in the database. Please select another port.';
            showStatus(errorMessage, 'warning');
        } else if (error.message && error.message.includes('coordinates are missing')) {
            errorMessage = 'Port geometry data is incomplete. Please select another port.';
            showStatus(errorMessage, 'warning');
        } else {
            showStatus('Intelligence Retrieval Error: ' + errorMessage, 'error');
        }

        // Clear the display
        portInfoPanel.style.display = 'none';
        mapManager.clearPortMarker();
        mapManager.clearDrawings();
        updateJSONView();
    }
});

function renderPortDetails(portInfoData, portData) {
    // Safety checks for port data
    if (!portData || !portData.features || portData.features.length === 0) {
        console.error('Invalid port data structure');
        return;
    }

    const feature = portData.features[0];
    if (!feature || !feature.properties) {
        console.error('Feature or properties missing');
        return;
    }

    const props = feature.properties;
    const coords = feature.geometry?.coordinates;

    document.getElementById('info-name').textContent = props.name || '-';
    document.getElementById('info-locode').textContent = props.un_locode || '-';

    if (coords && coords.length >= 2) {
        infoLat.value = coords[1].toFixed(4);
        infoLon.value = coords[0].toFixed(4);
    } else {
        infoLat.value = '';
        infoLon.value = '';
    }

    const badge = document.getElementById('info-boundary');
    if (portInfoData.has_boundary) {
        badge.textContent = 'Verified ✔';
        badge.className = 'badge badge-success';
    } else {
        badge.textContent = 'Pending Verification';
        badge.className = 'badge badge-warning';
    }

    // Process Extra Intelligence Fields
    const extraInfo = document.getElementById('extra-info');
    document.getElementById('info-address').textContent = props.address || 'N/A';

    // Parse 'features' JSON string if it exists
    const suppliesList = document.getElementById('info-supplies');
    const commList = document.getElementById('info-comm');
    suppliesList.innerHTML = '';
    commList.innerHTML = '';

    if (props.features) {
        try {
            const features = typeof props.features === 'string' ? JSON.parse(props.features) : props.features;

            if (features.supplies) {
                features.supplies.slice(0, 10).forEach(s => {
                    const li = document.createElement('li');
                    li.textContent = s;
                    suppliesList.appendChild(li);
                });
            }
            if (features.communication) {
                features.communication.slice(0, 10).forEach(c => {
                    const li = document.createElement('li');
                    li.textContent = c;
                    commList.appendChild(li);
                });
            }
        } catch (e) { console.error('Features Parse Fail', e); }
    }

    extraInfo.style.display = 'block';
    portInfoPanel.style.display = 'block';

    // Refresh Lucide icons for new content
    if (window.lucide) {
        window.lucide.createIcons();
    }
}

saveBtn.addEventListener('click', async () => {
    if (!portEditor.currentPort) return;
    try {
        saveBtn.disabled = true;
        showStatus('Commiting Boundary to Main Registry...', 'info');

        const drawn = mapManager.getDrawnGeoJSON();
        const merged = portEditor.mergeWithBoundary(drawn);
        const result = await portEditor.savePortBoundary(portEditor.currentPort, merged);

        showStatus(`Commit Verified: ${portEditor.currentPort}`, 'success');
        await updateStats();
        const ports = await portEditor.loadPorts();
        populatePortSelect(ports);
        setTimeout(() => hideStatus(), 3000);
    } catch (e) {
        showStatus('Commit Error: ' + e.message, 'error');
        saveBtn.disabled = false;
    }
});

clearBtn.addEventListener('click', () => {
    if (confirm('Critical: Reset active drawing layer? Unsaved coordinates will be purged.')) {
        mapManager.clearDrawings();
        updateJSONView();
    }
});

// Event: Port Search
portSearch.addEventListener('input', (e) => {
    const term = e.target.value.toLowerCase();
    const filtered = allPorts.filter(p =>
        p.name.toLowerCase().includes(term) ||
        (p.un_locode && p.un_locode.toLowerCase().includes(term)) ||
        p.locode.toLowerCase().includes(term)
    );
    populatePortSelect(filtered);
});

// Event: Copy JSON
copyBtn.addEventListener('click', () => {
    const content = jsonEditor.value;
    navigator.clipboard.writeText(content).then(() => {
        showStatus('GeoJSON copied to clipboard', 'success');
        setTimeout(() => hideStatus(), 2000);
    }).catch(err => {
        showStatus('Failed to copy: ' + err, 'error');
    });
});

// Event: Next Pending Port
nextPendingBtn.addEventListener('click', () => {
    const next = allPorts.find(p => !p.has_boundary);
    if (next) {
        portSelect.value = next.port_id;
        portSelect.dispatchEvent(new Event('change'));
        showStatus(`Jumping to: ${next.name}`, 'info');
    } else {
        showStatus('Bravo! All ports in current registry have boundaries.', 'success');
    }
});

// Event: Download GeoJSON
downloadBtn.addEventListener('click', () => {
    const content = jsonEditor.value;
    const blob = new Blob([content], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${portEditor.currentPort || 'port'}_boundary.geojson`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    showStatus('GeoJSON Download Initiated', 'success');
});

// Event: Coordinate Change
[infoLat, infoLon].forEach(input => {
    input.addEventListener('change', () => {
        const lat = parseFloat(infoLat.value);
        const lon = parseFloat(infoLon.value);
        if (!isNaN(lat) && !isNaN(lon)) {
            // Update the map marker without jumping the map
            mapManager.loadPortMarker([lon, lat], document.getElementById('info-name').textContent, false);

            // Update the internal GeoJSON feature
            const feature = portEditor.getCurrentPortFeature();
            if (feature) {
                feature.geometry.coordinates = [lon, lat];
                updateJSONView();
            }
            showStatus('Base coordinates updated', 'info');
        }
    });
});

// Event: Toggle JSON Panel
toggleJsonBtn.addEventListener('click', () => {
    const isCollapsed = jsonPanel.classList.toggle('collapsed');
    const icon = toggleJsonBtn.querySelector('i');
    if (isCollapsed) {
        icon.setAttribute('data-lucide', 'chevron-left');
    } else {
        icon.setAttribute('data-lucide', 'chevron-right');
    }
    lucide.createIcons();
});

// Event: Port Marker Dragged
document.addEventListener('portMarkerMoved', (e) => {
    const { lat, lon } = e.detail;
    infoLat.value = lat.toFixed(4);
    infoLon.value = lon.toFixed(4);

    // Find the primary point feature (usually the first one)
    if (portEditor.currentPortData && portEditor.currentPortData.features) {
        const portFeature = portEditor.currentPortData.features.find(f => f.geometry.type === 'Point');
        if (portFeature) {
            portFeature.geometry.coordinates = [lon, lat];
            updateJSONView();
        }
    }
    showStatus('Coordinates synchronized from map', 'info');
});

// Update JSON view on drawing events
document.addEventListener('drawingChanged', (e) => {
    const hasDrawings = e.detail.hasDrawings;
    saveBtn.disabled = !hasDrawings || !portEditor.currentPort;
    clearBtn.disabled = !hasDrawings;
    downloadBtn.disabled = !portEditor.currentPort; // Allow downloading even without new drawings if port is selected
    updateJSONView();
});

function showStatus(message, type = 'info') {
    statusToast.textContent = message;
    statusToast.className = `status-toast status-${type}`;
    statusToast.style.display = 'block';
}
function hideStatus() { statusToast.style.display = 'none'; }

document.addEventListener('DOMContentLoaded', initializeApp);

// Event: Apply JSON Changes to Map
// Event: Apply JSON Changes to Map
applyJsonBtn.addEventListener('click', () => {
    try {
        const raw = jsonEditor.value;
        const geojson = JSON.parse(raw);

        if (!geojson || geojson.type !== 'FeatureCollection') {
            throw new Error('Invalid GeoJSON: Root must be FeatureCollection');
        }

        // 1. Update Port Location (Point) & Internal Data FIRST
        // We must do this before updating map boundaries, because map update triggers
        // updateJSONView(), which reads from internal data. If internal data is stale,
        // the JSON editor will be overwritten with old data.
        const pointFeature = geojson.features.find(f => f.geometry && f.geometry.type === 'Point');

        if (pointFeature) {
            const coords = pointFeature.geometry.coordinates;
            if (coords && coords.length === 2) {
                const [lon, lat] = coords;

                // Update Inputs
                infoLat.value = lat;
                infoLon.value = lon;

                // Update Name from Properties if available
                if (pointFeature.properties && pointFeature.properties.name) {
                    const newName = pointFeature.properties.name;
                    document.getElementById('info-name').textContent = newName;
                }

                // Update Map Marker
                mapManager.loadPortMarker([lon, lat], document.getElementById('info-name').textContent, false);

                // Update Internal Data
                if (portEditor.currentPortData) {
                    // Update the existing point feature or replace features list
                    // Use a clean array with just the point to start, boundaries added by mapManager
                    portEditor.currentPortData.features = [pointFeature];
                }
            }
        }

        // 2. Update Map Boundaries (Polygons/Lines)
        // This triggers 'drawingChanged' -> 'updateJSONView' -> Refreshes JSON Editor content
        mapManager.loadGeoJSON(geojson);

        showStatus('Changes applied to map visualization', 'success');

    } catch (e) {
        showStatus('JSON Parse Error: ' + e.message, 'error');
    }
});

// Event: Save JSON Changes (Apply + Commit)
saveJsonBtn.addEventListener('click', () => {
    // First apply the changes to ensure state is synced
    applyJsonBtn.click();

    // Then trigger the main save
    // We can simulate a click on the main save button if it's enabled
    if (!saveBtn.disabled) {
        saveBtn.click();
    } else {
        // If disabled (e.g. no port selected), show warning
        if (!portSelect.value) {
            showStatus('Select a port first', 'warning');
        } else {
            // Force save attempt
            saveBtn.disabled = false;
            saveBtn.click();
        }
    }
});

// Event: JSON Editor input (Character Count)
jsonEditor.addEventListener('input', () => {
    charCount.textContent = `${jsonEditor.value.length} characters`;
});
