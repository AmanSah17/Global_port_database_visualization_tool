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
        option.value = port.locode;
        option.textContent = `${port.name} [${port.un_locode || port.locode}]`;
        if (port.has_boundary) option.textContent += ' • Verified';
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

        renderPortDetails(info, portData);

        const feature = portEditor.getCurrentPortFeature();
        if (feature?.geometry?.coordinates) {
            mapManager.loadPortMarker(feature.geometry.coordinates, info.name);
        }

        mapManager.loadGeoJSON(portData);
        updateJSONView();

        showStatus('Data Environment Synchronized', 'success');
        setTimeout(() => hideStatus(), 2000);
    } catch (error) {
        showStatus('Intelligence Retrieval Error: ' + error.message, 'error');
    }
});

function renderPortDetails(portInfoData, portData) {
    const feature = portData.features[0];
    const props = feature.properties;
    const coords = feature.geometry.coordinates;

    document.getElementById('info-name').textContent = props.name || '-';
    document.getElementById('info-locode').textContent = props.un_locode || '-';

    if (coords) {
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
        portSelect.value = next.locode;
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
            // Update the map marker
            mapManager.loadPortMarker([lon, lat], document.getElementById('info-name').textContent);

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
