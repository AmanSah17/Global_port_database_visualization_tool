# 🦅 Deep Darshak: Chinese Port Intelligence Database
**Crimson Energy Intelligence Suite**

Comprehensive data collection and visualization environment for Chinese port infrastructure.

## 📁 Project Overview

This repository contains tools for scraping, processing, and refining spatial data for over 270 Chinese ports. It includes a high-performance scraping engine and a premium web-based boundary editor for human-in-the-loop verification.

## 🚀 Components

### 1. 🔍 Scraping Engine (`scrape_searates_geojson.py`)
- **Source**: SeaRates global port directory.
- **Functionality**:
    - Converts SeaRates URLs to English-localized pages.
    - Extracts coordinates, UN/LOCODEs, addresses, and port services.
    - Resolves missing LOCODEs using a CSV-based mapping system.
    - Outputs standardized GeoJSON FeatureCollections for each port.
- **Logs**: Detailed execution logs are stored in `scraping_log_detailed.txt`.

### 2. 🎭 Deep Darshak Boundary Editor (`port_boundary_editor/`)
A sophisticated web application for creating and verifying precise port boundaries.

- **Premium UI**: Sophisticated dark/creme theme with glassmorphism and Lucide icons.
- **Map Intelligence**: Integrated Google Satellite (with English labels), Google Streets, and OSM.
- **Workflow Tools**:
    - **Search**: Real-time port filtering by name or LOCODE.
    - **Next Pending**: Quickly jump to the next port requiring boundary definition.
    - **Live GeoJSON**: Real-time source view with "Copy to Clipboard" and "Download" functionality.
- **Architecture**:
    - **Backend**: FastAPI (Python) with OOP PortManager.
    - **Frontend**: Vanilla JS with Leaflet.js and Leaflet.draw.

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- Modern Web Browser (Chrome/Edge recommended)

### Setup Instructions

1. **Scraping Data** (If needed):
   ```bash
   python scrape_searates_geojson.py
   ```

2. **Launching the Boundary Editor**:
   ```bash
   cd port_boundary_editor
   ./start.sh
   ```
   *Note: `start.sh` automatically manages the Python virtual environment and starts the FastAPI server.*

3. **Access the UI**:
   Open [http://localhost:8000](http://localhost:8000)

## 📊 Directory Structure

- `searates_port_details_geojson/`: Standardized port metadata (Input for Editor).
- `port_boundary_editor/`:
    - `backend/`: FastAPI server and data management logic.
    - `frontend/`: UI components, styles, and map logic.
    - `data/output/`: Verified boundaries (GeoJSON).
- `scrape_searates_geojson.py`: The primary scraping script.
- `scraping_log.txt`: Summary of data collection.

## 📐 Data Standards

- **Projection**: EPSG:4326 (WGS 84).
- **Format**: GeoJSON FeatureCollection.
- **Attributes**: `name`, `un_locode`, `address`, `features` (Supplies/Communication), `boundary_created` (Timestamp).

---
*Part of the Crimson Energy Port Analytics Environment.*
