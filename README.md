# Deep Darshak: Global Port Database & Visualization Tool (V1.2)

Deep Darshak is a comprehensive web application for managing, visualizing, and editing global port data. It combines a robust Python FastAPI backend with a dynamic vanilla JavaScript frontend to provide an intuitive interface for port authorities, maritime researchers, and data analysts.

**Version 1.2** introduces enhanced maritime layer rendering, including Straits, EEZ Zones, Coastlines, and FAO Fishing Areas, with professional styling and real-time statistics.

## 🌟 Features

*   **Interactive Map Interface**: Visualize ports and their boundaries on a global map using Leaflet.js.
*   **Maritime Intelligence Layers**:
    *   **Straits**: Major maritime passages with detailed metadata.
    *   **EEZ Zones**: Exclusive Economic Zones for global maritime jurisdiction.
    *   **Territorial & Contiguous Seas**: International maritime boundaries (12nm/24nm).
    *   **FAO Fishing Areas**: Global fishing zones.
    *   **Coastlines**: Detailed global coastline data.
*   **Port Editor**: Create and edit port polygon boundaries with precision drawing tools.
*   **Metadata Management**: Manage detailed port information including administrative details, physical constraints, and trade data.
*   **PostgreSQL/PostGIS Integration**: High-performance spatial database backend for efficient geospatial queries.

## 🚀 Getting Started

### Prerequisites

*   **Python 3.10+**
*   **PostgreSQL 14+** with **PostGIS** extension enabled.
*   **Database**: Ensure you have a database named `port_geodata`.

### Installation & Setup

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/AmanSah17/Global_port_database_visualization_tool.git
    cd Global_port_database_visualization_tool
    ```

2.  **Configure Environment**
    Create a `.env` file in the `port_api/` directory:
    ```ini
    DB_HOST=localhost
    DB_PORT=5432
    DB_NAME=port_geodata
    DB_USER=postgres
    DB_PASS=your_password
    DB_SSLMODE=disable
    ```

3.  **Install Dependencies**
    ```bash
    pip install -r port_api/backend/requirements.txt
    ```

### 🗄️ Database Initialization

1.  **Initialize Port Tables**
    From the root directory:
    ```bash
    python create_db.py
    ```

2.  **Initialize Maritime Schema**
    This creates the tables for straits, coastlines, and maritime zones.
    ```bash
    cd port_api
    python create_maritime_schema.py
    ```

### 📥 Data Ingestion

1.  **Ingest Port Data**
    ```bash
    python sanitize_and_push_ports.py
    ```

2.  **Ingest Maritime Layers**
    Ensure your GeoJSON sources are in the `reference_data` directory, then run:
    ```bash
    cd port_api
    python ingest_maritime_data.py
    ```
    *Note: This script processes Straits, India Coastlines, EEZ, and Territorial Seas.*

### 🏃 Running the Application

1.  **Start the Backend Server**
    ```bash
    cd port_api
    python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
    ```

2.  **Access the Visualization**
    Open your browser and navigate to: `http://localhost:8000/visualization`

## 📂 Project Structure

*   `port_api/`: Main application source code.
    *   `backend/`: FastAPI application, models, and maritime services.
    *   `frontend/`: HTML, CSS, and dynamic JavaScript (`port_viz.js`).
*   `port_api/ingest_maritime_data.py`: Primary script for maritime layer synchronization.
*   `port_api/create_maritime_schema.py`: Schema setup for spatial data.

## 🛠️ Tech Stack

*   **Backend**: Python, FastAPI, SQLAlchemy, GeoAlchemy2
*   **Database**: PostgreSQL + PostGIS
*   **Frontend**: HTML5, Vanilla JavaScript, Leaflet.js

## 📄 License

[MIT License](LICENSE)

## 👤 Author

**Aman Sah**
