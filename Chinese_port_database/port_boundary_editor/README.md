# 🦅 Deep Darshak | Port Boundary Editor
**Crimson Energy Intelligence Suite**

A professional web-based environment for defining and verifying precise port boundaries for the global registry, specialized for Chinese port infrastructure.

## 🚀 Key Features

- 🎭 **Crimson Premium UI** - Sophisticated dark/creme theme with glassmorphism and Lucide icons.
- 🗺️ **Multi-Source Intelligence** - Integrated Google Satellite (English labels), Google Streets, and OSM.
- 🔍 **Global Port Registry** - Real-time searching and filtering of over 270 Chinese ports.
- 📐 **Drawing Suite** - High-precision geometry tools (Polygons, polylines, rects) themed for clarity.
- ⚡ **Workflow Optimizer** - "Next Pending" button to jump between verification tasks instantly.
- 📄 **GeoJSON Source View** - Live-updating source panel with copy-to-clipboard and file download.
- 📊 **Progress Dashboard** - Dynamic statistics on registry completion status.

## Architecture

### Backend (FastAPI)
- RESTful API for port data management
- Object-oriented design with PortManager class
- Automatic output directory management

### Frontend
- Leaflet.js for mapping
- Leaflet.draw for boundary creation
- Modular JavaScript (MapManager, PortEditor, App)

## Installation

### 1. Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Start Backend Server

```bash
cd backend
python app.py
```

The API will be available at `http://localhost:8000`

### 3. Open Frontend

Navigate to `http://localhost:8000` in your browser.

## Usage

1. **Select a Port** - Choose from the dropdown (276 Chinese ports available)
2. **View Port Location** - Port marker appears on map with English labels
3. **Draw Boundary** - Use polygon tool to outline port boundary
4. **Edit if Needed** - Modify vertices, delete, or redraw
5. **Save** - Click "Save Boundary" to export to output folder

## Directory Structure

```
port_boundary_editor/
├── backend/
│   ├── app.py              # FastAPI application
│   ├── port_manager.py     # Port data management (OOP)
│   └── requirements.txt
├── frontend/
│   ├── index.html          # Main UI
│   ├── js/
│   │   ├── app.js          # Main application logic
│   │   ├── map_manager.js  # Map & drawing controls
│   │   └── port_editor.js  # API communication
│   └── css/
│       └── styles.css
└── data/
    ├── input/              # (Symlinked to searates_port_details_geojson)
    └── output/             # Ports with boundaries
```

## API Endpoints

- `GET /` - Serve frontend
- `GET /api/ports` - List all ports
- `GET /api/port/{locode}` - Get port GeoJSON
- `POST /api/port/{locode}/boundary` - Save port with boundary
- `GET /api/stats` - Get completion statistics

## Map Layers

1. **Google Satellite (English)** - Default, best for Chinese locations
2. **Google Streets (English)** - Alternative street view
3. **OpenStreetMap** - Fallback option

## Output Format

Saved files are GeoJSON FeatureCollections containing:
- Original port point feature
- Boundary polygon(s)
- Additional drawn features (lines, points)
- Metadata (creation timestamp, feature types)

## Technologies

- **Backend**: FastAPI, Python 3.8+
- **Frontend**: Leaflet.js, Leaflet.draw
- **Data Format**: GeoJSON
