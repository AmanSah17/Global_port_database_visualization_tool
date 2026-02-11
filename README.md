# Deep Darshak: Global Port Database & Visualization Tool

Deep Darshak is a comprehensive web application for managing, visualizing, and editing global port data. It combines a robust Python FastAPI backend with a dynamic vanilla JavaScript frontend to provide an intuitive interface for port authorities, maritime researchers, and data analysts.

## 🌟 Features

*   **Interactive Map Interface**: Visualize ports and their boundaries on a global map using Leaflet.js.
*   **Port Editor**: Create and edit port polygon boundaries with precision drawing tools.
*   **Metadata Management**: Manage detailed port information including administrative details, physical constraints, and trade data.
*   **Visualization Dashboard**: A dedicated mode for viewing port data with advanced filtering and search capabilities.
*   **Analytics**: View statistical breakdowns of port data by country, state, and verified status.
*   **Secure Authentication**: JWT-based authentication system to protect data integrity.
*   **PostgreSQL/PostGIS Integration**: High-performance spatial database backend for efficient geospatial queries.

## 🚀 Getting Started

### Prerequisites

*   **Python 3.10+**
*   **PostgreSQL 14+** with **PostGIS** extension enabled.
*   **Node.js** (optional, for package management if extended).

### Installation

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/AmanSah17/Global_port_database_visualization_tool.git
    cd Global_port_database_visualization_tool
    ```

2.  **Set Up Database**
    Ensure PostgreSQL is running and create the `port_geodata` database. You can use the provided script (update credentials in `.env` first):
    ```bash
    python create_db.py
    ```

3.  **Configure Environment**
    Create a `.env` file in `port_api/` with your database credentials:
    ```ini
    DB_HOST=localhost
    DB_PORT=5432
    DB_NAME=port_geodata
    DB_USER=postgres
    DB_PASS=your_password
    DB_SSLMODE=allow
    SECRET_KEY=your_secret_key
    ```

4.  **Install Backend Dependencies**
    ```bash
    cd port_api
    pip install -r requirements.txt
    ```
    *(Note: Ensure `fastapi`, `uvicorn`, `sqlalchemy`, `psycopg2`, `geoalchemy2`, `python-jose`, `passlib`, `slowapi` are installed)*

5.  **Migrate Data** (Optional)
    If you have initial GeoJSON data:
    ```bash
    python sanitize_and_push_ports.py
    ```

### Running the Application

1.  **Start the Backend Server**
    ```bash
    cd port_api
    python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
    ```

2.  **Access the Application**
    Open your browser and navigate to: http://localhost:8000

## 📂 Project Structure

*   `port_api/`: Main application source code.
    *   `backend/`: FastAPI application, models, schemas, and service logic.
    *   `frontend/`: HTML, CSS, and JavaScript assets.
*   `api_ready_geojson/`: Directory for input GeoJSON files.
*   `sanitize_and_push_ports.py`: Script to ingest GeoJSON data into the database.
*   `create_db.py`: Database initialization script.

## 🛠️ Tech Stack

*   **Backend**: Python, FastAPI, SQLAlchemy, Pydantic
*   **Database**: PostgreSQL, PostGIS
*   **Frontend**: HTML5, CSS3, Vanilla JavaScript, Leaflet.js
*   **Authentication**: OAuth2 with JWT Bearer tokens

## 📄 License

[MIT License](LICENSE)

## 👤 Author

**Aman Sah**
