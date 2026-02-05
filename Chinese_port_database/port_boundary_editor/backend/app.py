"""
FastAPI Backend for Port Boundary Editor
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Dict
import os
from pathlib import Path

from port_manager import PortManager

# Initialize FastAPI app
app = FastAPI(title="Port Boundary Editor API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Port Manager
BASE_DIR = Path(__file__).parent.parent
INPUT_DIR = Path(os.getenv("INPUT_DIR", str(BASE_DIR.parent / "searates_port_details_geojson")))
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", str(BASE_DIR / "data" / "output")))

port_manager = PortManager(str(INPUT_DIR), str(OUTPUT_DIR))

# Serve frontend static files
FRONTEND_DIR = BASE_DIR / "frontend"
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


# Pydantic models
class PortBoundaryData(BaseModel):
    geojson: Dict


# API Endpoints
@app.get("/")
async def root():
    """Serve the main HTML page."""
    index_path = FRONTEND_DIR / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    raise HTTPException(status_code=404, detail="Frontend not found")


@app.get("/api/ports")
async def list_ports():
    """List all available ports."""
    try:
        ports = port_manager.list_ports()
        return {
            "success": True,
            "count": len(ports),
            "ports": ports
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/port/{locode}")
async def get_port(locode: str):
    """Get specific port GeoJSON data."""
    port_data = port_manager.get_port(locode)
    
    if port_data is None:
        raise HTTPException(status_code=404, detail=f"Port {locode} not found")
    
    # Validate GeoJSON structure
    if not isinstance(port_data, dict) or port_data.get('type') != 'FeatureCollection':
        raise HTTPException(status_code=500, detail=f"Invalid GeoJSON structure for port {locode}")
    
    # Ensure features array exists
    if 'features' not in port_data:
        port_data['features'] = []
    
    # Validation removed to allow editing of ports with missing data
    # The frontend will handle the empty/invalid state and allow users to fix it.
    
    return {
        "success": True,
        "locode": locode,
        "data": port_data
    }


@app.post("/api/port/{locode}/boundary")
async def save_port_boundary(locode: str, boundary_data: PortBoundaryData):
    """Save port with boundary polygon."""
    try:
        success = port_manager.save_port_with_boundary(locode, boundary_data.geojson)
        
        if success:
            return {
                "success": True,
                "message": f"Boundary saved for port {locode}",
                "output_path": str(OUTPUT_DIR / f"{locode}.geojson")
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to save boundary")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stats")
async def get_stats():
    """Get statistics about ports and boundaries."""
    ports = port_manager.list_ports()
    total = len(ports)
    with_boundaries = sum(1 for p in ports if p['has_boundary'])
    
    return {
        "success": True,
        "stats": {
            "total_ports": total,
            "with_boundaries": with_boundaries,
            "without_boundaries": total - with_boundaries,
            "completion_percentage": round((with_boundaries / total * 100) if total > 0 else 0, 2)
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
