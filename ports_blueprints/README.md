# 🚢 DEEP-DARSHAK Port Visualization System

A comprehensive visualization system for all Indian ports with geographical boundaries, built with FastAPI, SQLite, and Leaflet.js.

## Features

- 📍 **205 Indian Ports** - Complete database with coordinates and metadata
- 🗺️ **17 Ports with Boundaries** - Detailed boundary polygons for major ports
- 🔍 **Smart Search** - Search by port name or UN/LOCODE
- 📊 **Rich Metadata** - Tidal range, channel depth, vessel specifications, berths, and more
- 🎨 **Modern UI** - Dark ocean theme with glassmorphism and smooth animations
- 🌍 **Interactive Map** - Built with Leaflet.js for smooth navigation

## Quick Start

### 1. Process Port Data

```bash
python3 scripts/parse_port_data.py
```

This will:
- Parse port boundaries from `Copy_ports_boundaries.json`
- Match with UN/LOCODE from `Indian_port_database_0.1.csv`
- Generate `processed_ports.json` with normalized data

### 2. Start Backend API

```bash
cd backend
pip3 install -r requirements.txt
python3 -m uvicorn main:app --reload --port 8000
```

Backend will be available at: http://localhost:8000
- API docs: http://localhost:8000/docs
- API: http://localhost:8000/api/ports

### 3. Launch Frontend

Simply open the frontend HTML file in your browser:

```bash
cd frontend
# Option 1: Direct file access
open index.html  # macOS
xdg-open index.html  # Linux

# Option 2: Use a simple HTTP server (recommended)
python3 -m http.server 3000
# Then visit: http://localhost:3000
```

## Project Structure

```
ports_blueprints/
├── scripts/
│   └── parse_port_data.py          # Data processing script
├── backend/
│   ├── main.py                      # FastAPI application
│   ├── database.py                   # SQLAlchemy models
│   ├── routes.py                     # API endpoints
│   ├── requirements.txt              # Python dependencies
│   └── ports.db                      # SQLite database (auto-generated)
├── frontend/
│   ├── index.html                    # Main HTML
│   ├── style.css                     # Styles with glassmorphism
│   └── main.js                       # Leaflet map application
├── Copy_ports_boundaries.json        # Source: Port boundaries
├── Indian_port_database_0.1.csv      # Source: Port metadata
└── processed_ports.json              # Generated: Normalized data
```

## API Endpoints

### GET /api/ports
Get all ports with optional filters

**Query Parameters:**
- `state` - Filter by state name
- `has_boundary` - Filter ports with/without boundary data

**Example:**
```bash
curl "http://localhost:8000/api/ports?state=Gujarat&has_boundary=true"
```

### GET /api/ports/{id}
Get specific port with full details including boundary

**Example:**
```bash
curl "http://localhost:8000/api/ports/1"
```

### GET /api/ports/search?q={query}
Search ports by name or UN/LOCODE

**Example:**
```bash
curl "http://localhost:8000/api/ports/search?q=Mumbai"
```

### GET /api/states
List all states with port counts

### GET /api/stats
Get comprehensive statistics

## Data Sources

### Ports with Boundaries (17)
- Mumbai
- JNPT (Jawaharlal Nehru Port Trust)
- Mormugao
- New Mangalore
- Cochin (Kochi)
- Kamarajar
- Tuticorin (V.O. Chidambaranar)
- Vishakhapatnam
- Paradip
- Kolkata
- Kandla
- And more...

### Port Metadata
Each port includes (when available):
- **UN/LOCODE** - Universal Location Code
- **Coordinates** - Latitude and Longitude
- **State** - Indian state
- **Tidal Range** - In meters
- **Channel Depth** - In meters
- **Max Vessel Dimensions** - Length, beam, draft
- **Harbor Type** - Classification
- **Berths** - Available berth count

## Technology Stack

### Backend
- **FastAPI** - Modern, fast web framework
- **SQLAlchemy** - SQL toolkit and ORM
- **SQLite** - Lightweight database
- **Uvicorn** - ASGI server

### Frontend
- **Leaflet.js** - Interactive map library
- **Vanilla JavaScript** - No frameworks needed
- **Modern CSS** - Glassmorphism, animations
- **Google Fonts** - Inter typeface

## Development

### Adding New Ports

1. Add boundary data to `Copy_ports_boundaries.json`
2. Add metadata to `Indian_port_database_0.1.csv`
3. Re-run data processing script
4. Restart backend to reload database

### Customizing Map Styles

Edit `frontend/style.css` and modify CSS variables:

```css
:root {
    --deep-ocean: #0a192f;
    --bright-blue: #64ffda;
    --cyan: #00d9ff;
    /* ... */
}
```

### API Documentation

Visit http://localhost:8000/docs for interactive Swagger documentation

## Screenshots

### Main Map View
- Interactive map with all 205 ports
- Dark ocean theme with custom markers
- Smooth zoom and pan controls

### Port Details Panel
- Comprehensive port information
- Boundary visualization on map
- Rich metadata display

### Search Functionality
- Real-time search results
- Highlighted matching text
- Quick port navigation

## License

This project is built for DEEP-DARSHAK maritime visualization system.

## Support

For issues or questions, please ensure:
1. Backend API is running on port 8000
2. Frontend can access the API (check CORS)
3. Port data has been processed successfully

## Future Enhancements

- [ ] Add more port boundaries
- [ ] Integrate vessel traffic data
- [ ] Port-to-port routing
- [ ] Export functionality (GeoJSON, KML)
- [ ] Advanced filtering by port specifications
- [ ] Mobile app version
