// API Testing Logic

const API_BASE = window.location.origin; // Use current origin (localhost:8000)
const API_KEY = "test123";

// Store templates
const templates = {};

document.addEventListener('DOMContentLoaded', () => {
    // Cache templates
    ['health', 'ports', 'port_detail', 'search', 'stats', 'metrics'].forEach(id => {
        const el = document.getElementById(`tpl-${id}`);
        if (el) templates[id] = el.innerHTML;
    });
});

function loadTest(type) {
    const panel = document.getElementById('test-panel');
    const content = templates[type];

    // Update active state in sidebar
    document.querySelectorAll('.endpoint-card').forEach(el => el.classList.remove('active'));
    document.querySelector(`.endpoint-card[onclick="loadTest('${type}')"]`)?.classList.add('active');

    // Render content
    panel.innerHTML = content + `
        <div class="response-area" id="response-area" style="display:none">
            <div class="response-header">
                <span id="res-status" class="status-badge"></span>
                <span id="res-time"></span>
            </div>
            <pre id="res-body"></pre>
        </div>
    `;

    lucide.createIcons();
}

async function makeRequest(endpoint, options = {}) {
    const area = document.getElementById('response-area');
    const statusEl = document.getElementById('res-status');
    const timeEl = document.getElementById('res-time');
    const bodyEl = document.getElementById('res-body');

    area.style.display = 'block';
    bodyEl.textContent = 'Loading...';
    statusEl.className = 'status-badge';
    statusEl.textContent = '...';

    const startTime = performance.now();

    try {
        const headers = {
            'api-key': API_KEY,
            ...options.headers
        };

        const res = await fetch(`${API_BASE}${endpoint}`, {
            ...options,
            headers
        });

        const endTime = performance.now();
        const duration = (endTime - startTime).toFixed(0);

        timeEl.textContent = `${duration}ms`;
        statusEl.textContent = `${res.status} ${res.statusText}`;
        statusEl.classList.add(res.ok ? 'status-200' : 'status-error');

        let data;
        const contentType = res.headers.get("content-type");
        if (contentType && contentType.indexOf("application/json") !== -1) {
            data = await res.json();
            bodyEl.textContent = JSON.stringify(data, null, 2);
        } else {
            data = await res.text();
            bodyEl.textContent = data;
        }

    } catch (err) {
        statusEl.textContent = 'Network Error';
        statusEl.classList.add('status-error');
        bodyEl.textContent = err.toString();
    }
}

// Handler Functions

function runHealthCheck() {
    makeRequest('/health');
}

function runListPorts() {
    const page = document.getElementById('input-page').value;
    const size = document.getElementById('input-size').value;
    makeRequest(`/api/v0/ports?page=${page}&page_size=${size}`);
}

function runPortDetail() {
    const uuid = document.getElementById('input-uuid').value;
    if (!uuid) { alert('Please enter a UUID'); return; }
    makeRequest(`/api/v0/ports/${uuid}`);
}

function runSearch() {
    const q = document.getElementById('input-query').value;
    const country = document.getElementById('input-country').value;

    if (!q) { alert('Please enter a query'); return; }

    let url = `/api/v0/ports/search/advanced?q=${encodeURIComponent(q)}`;
    if (country) url += `&country=${encodeURIComponent(country)}`;

    makeRequest(url);
}

function runStats() {
    makeRequest('/api/v0/ports/data/statistics');
}

function runMetrics() {
    makeRequest('/metrics');
}
