from fastapi import FastAPI, Depends, HTTPException, Query, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response, FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Optional, Dict
import time
from datetime import datetime
from pathlib import Path
from pydantic import BaseModel
import os

from database import SessionLocal, UsersSessionLocal, engine, Base
from user_models import User, UserBoundary, init_users_db
from boundary_stats import compute_polygon_statistics
from redis_cache import (
    cache_user_session,
    get_session_ttl,
    invalidate_session,
    get_cache_status,
    SESSION_TTL_SECONDS,
)
from auth import verify_api_key
from port_service import search_ports_by_name
from port_service_extended import (
    get_port_by_id,
    get_ports_paginated,
    get_ports_by_country,
    get_ports_with_geometry,
    get_port_statistics,
    search_ports_advanced
)
from schemas import (
    PortResponse, 
    PortDetailResponse, 
    PortListResponse, 
    PortGeometryResponse,
    PortStatisticsResponse,
    HealthCheckResponse,
    PaginationMetadata,
    PortBoundaryUpdate,
    PortMetadataUpdate
)
from logging_config import setup_logging, LoggingMiddleware, get_logger
from monitoring import get_metrics

# Import PortManager from copied file
from port_manager_file import PortManager

# Initialize logging
logger = setup_logging()

app = FastAPI(
    title="Deep Darshak Port System",
    description="Unified API for Port Data and Boundary Editing",
    version="1.2.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add logging middleware
app.add_middleware(LoggingMiddleware)

# --- Rate Limiting Setup ---
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# --- Auth Constants ---
from auth_service import (
    create_access_token,
    get_current_user,
    get_password_hash,
    verify_password,
    oauth2_scheme,
    ACCESS_TOKEN_EXPIRE_MINUTES,
)
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta

# --- Configuration for Port Boundary Editor ---
# --- Configuration for Port Boundary Editor ---
BASE_DIR = Path(__file__).parent.resolve()
DATA_DIR = Path(os.getenv("DATA_DIR", str(BASE_DIR / "data")))
FRONTEND_DIR = Path(os.getenv("FRONTEND_DIR", str(BASE_DIR.parent / "frontend")))
INPUT_DIR = Path(os.getenv("INPUT_DIR", str(DATA_DIR / "input")))
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", str(DATA_DIR / "output")))

# Ensure directories exist
INPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Initialize Port Manager
port_manager = PortManager(str(INPUT_DIR), str(OUTPUT_DIR))

# Pydantic model for boundary saving
class PortBoundaryData(BaseModel):
    geojson: Dict

# Mount Frontend Static Files
STATIC_DIR = Path(os.getenv("STATIC_DIR", str(FRONTEND_DIR / "static")))

if not STATIC_DIR.exists():
    logger.warning(f"Static directory not found at {STATIC_DIR}, trying local fallback")
    STATIC_DIR = BASE_DIR / "static"

if STATIC_DIR.exists():
    logger.info(f"Mounting static files from: {STATIC_DIR}")
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
else:
    logger.error(f"Failed to find static directory at {STATIC_DIR} or {BASE_DIR / 'static'}")

# --------------------------------------------

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_users_db():
    db = UsersSessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.on_event("startup")
def on_startup():
    """Initialize users PostgreSQL database and Redis cache connection."""
    init_users_db()
    get_cache_status()


class UserRegisterRequest(BaseModel):
    username: str
    password: str
    email: Optional[str] = None
    full_name: Optional[str] = None


def _build_session_payload(user: User) -> dict:
    return {
        "user_id": str(user.id),
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
    }


@app.post("/api/v0/auth/register", status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
async def register_user(
    request: Request,
    payload: UserRegisterRequest,
    users_db: Session = Depends(get_users_db),
):
    """Save new user credentials in PostgreSQL and cache a 7-day login session in Redis."""
    username = payload.username.strip()
    email = payload.email.strip() if payload.email else None
    full_name = payload.full_name.strip() if payload.full_name else None

    if len(username) < 3:
        raise HTTPException(status_code=400, detail="Username must be at least 3 characters")
    if len(payload.password) < 4:
        raise HTTPException(status_code=400, detail="Password must be at least 4 characters")

    if users_db.query(User).filter(User.username == username).first():
        raise HTTPException(status_code=409, detail="Username already exists")
    if email and users_db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="Email already registered")

    new_user = User(
        username=username,
        email=email,
        full_name=full_name,
        hashed_password=get_password_hash(payload.password),
        is_active=True,
    )
    users_db.add(new_user)
    users_db.commit()
    users_db.refresh(new_user)

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": new_user.username}, expires_delta=access_token_expires
    )
    session_data = _build_session_payload(new_user)
    cache_user_session(access_token, session_data, ttl_seconds=SESSION_TTL_SECONDS)

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in_seconds": SESSION_TTL_SECONDS,
        "user": session_data,
        "cache": get_cache_status(),
    }


@app.post("/api/v0/token")
@limiter.limit("10/minute")
async def login_for_access_token(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    users_db: Session = Depends(get_users_db),
):
    """Authenticate against PostgreSQL users_db and cache session in Redis for 7 days."""
    identifier = form_data.username.strip()
    user = (
        users_db.query(User)
        .filter((User.username == identifier) | (User.email == identifier))
        .first()
    )
    if not user or not user.is_active or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    session_data = _build_session_payload(user)
    cache_user_session(access_token, session_data, ttl_seconds=SESSION_TTL_SECONDS)

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in_seconds": SESSION_TTL_SECONDS,
        "user": session_data,
        "cache": get_cache_status(),
    }


@app.get("/api/v0/auth/me")
async def get_auth_me(
    current_user: dict = Depends(get_current_user),
    token: str = Depends(oauth2_scheme),
):
    """Return current authenticated user and remaining Redis 7-day session TTL."""
    return {
        "user": current_user,
        "ttl_seconds": get_session_ttl(token),
        "cache": get_cache_status(),
    }


@app.post("/api/v0/auth/logout")
async def logout_user(token: str = Depends(oauth2_scheme)):
    """Invalidate the cached session in Redis."""
    invalidate_session(token)
    return {"success": True, "message": "Session cleared from Redis cache"}


# --- Per-User Custom Boundaries & Area Statistics Endpoints ---

class UserBoundaryCreateRequest(BaseModel):
    name: str
    user_defined_code: str
    shape_type: str = "polygon"
    geojson: Dict


def _serialize_user_boundary(b: UserBoundary) -> dict:
    return {
        "id": str(b.id),
        "user_id": str(b.user_id),
        "name": b.name,
        "user_defined_code": b.user_defined_code,
        "shape_type": b.shape_type,
        "geojson": b.geojson,
        "statistics": {
            "area_sq_nm": b.area_sq_nm,
            "area_sq_km": b.area_sq_km,
            "perimeter_nm": b.perimeter_nm,
            "vertex_count": b.vertex_count,
            "centroid_lat": b.centroid_lat,
            "centroid_lon": b.centroid_lon,
            "bbox": b.bbox,
        },
        "created_at": b.created_at.isoformat() if b.created_at else None,
        "updated_at": b.updated_at.isoformat() if b.updated_at else None,
    }


@app.get("/api/v0/user-boundaries")
@limiter.limit("30/minute")
async def list_user_boundaries(
    request: Request,
    current_user: dict = Depends(get_current_user),
    users_db: Session = Depends(get_users_db),
):
    """List all custom boundaries and area statistics saved by the current user."""
    boundaries = (
        users_db.query(UserBoundary)
        .filter(UserBoundary.user_id == current_user["user_id"])
        .order_by(UserBoundary.created_at.desc())
        .all()
    )
    return [_serialize_user_boundary(b) for b in boundaries]


@app.post("/api/v0/user-boundaries", status_code=status.HTTP_201_CREATED)
@limiter.limit("20/minute")
async def create_user_boundary(
    request: Request,
    payload: UserBoundaryCreateRequest,
    current_user: dict = Depends(get_current_user),
    users_db: Session = Depends(get_users_db),
):
    """Save a user-drawn polygon/rectangle boundary with computed nautical-mile area statistics."""
    name = payload.name.strip()
    code = payload.user_defined_code.strip()
    shape_type = payload.shape_type.strip().lower() or "polygon"

    if not name:
        raise HTTPException(status_code=400, detail="Boundary name is required")
    if not code:
        raise HTTPException(status_code=400, detail="User-defined code is required")

    try:
        stats = compute_polygon_statistics(payload.geojson)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    boundary = UserBoundary(
        user_id=current_user["user_id"],
        name=name,
        user_defined_code=code,
        shape_type=shape_type,
        geojson=payload.geojson,
        area_sq_nm=stats["area_sq_nm"],
        area_sq_km=stats["area_sq_km"],
        perimeter_nm=stats["perimeter_nm"],
        vertex_count=stats["vertex_count"],
        centroid_lat=stats["centroid_lat"],
        centroid_lon=stats["centroid_lon"],
        bbox=stats["bbox"],
    )
    users_db.add(boundary)
    users_db.commit()
    users_db.refresh(boundary)
    return _serialize_user_boundary(boundary)


@app.delete("/api/v0/user-boundaries/{boundary_id}")
@limiter.limit("20/minute")
async def delete_user_boundary(
    request: Request,
    boundary_id: str,
    current_user: dict = Depends(get_current_user),
    users_db: Session = Depends(get_users_db),
):
    """Delete a custom boundary owned by the current user."""
    boundary = (
        users_db.query(UserBoundary)
        .filter(
            UserBoundary.id == boundary_id,
            UserBoundary.user_id == current_user["user_id"],
        )
        .first()
    )
    if not boundary:
        raise HTTPException(status_code=404, detail="Boundary not found")
    users_db.delete(boundary)
    users_db.commit()
    return {"success": True, "deleted_id": boundary_id}

@app.get("/health", response_model=HealthCheckResponse)
def health_check(db: Session = Depends(get_db)):
    """API Health Check"""
    start_time = time.time()
    db_connected = False
    try:
        # Test database connection
        db.execute(text("SELECT 1"))
        db_connected = True
        get_metrics().record_db_query((time.time() - start_time) * 1000)
    except Exception as e:
        logger.error(f"Health check database failure: {str(e)}")
        get_metrics().record_db_query((time.time() - start_time) * 1000, error=True)
    
    metrics = get_metrics().get_metrics_summary()
    
    return {
        "status": "healthy" if db_connected else "degraded",
        "timestamp": datetime.utcnow(),
        "database_connected": db_connected,
        "version": "1.1.0",
        "uptime_seconds": metrics["uptime_seconds"]
    }


@app.get("/metrics")
def metrics():
    """Prometheus metrics endpoint"""
    return Response(
        content=get_metrics().get_prometheus_metrics(),
        media_type="text/plain"
    )

# --- Editor Frontend Routes ---

@app.get("/")
async def root():
    """Serve the main Editor HTML page."""
    index_path = FRONTEND_DIR / "index.html"
    # Fallback to current dir if FRONTEND_DIR not set correctly for Docker
    if not index_path.exists():
         index_path = Path(__file__).parent / "static" / "index.html"
    
    if index_path.exists():
        return FileResponse(str(index_path))
    raise HTTPException(status_code=404, detail="Frontend not found")

@app.get("/test-api")
async def api_test_page():
    """Serve the API Test Dashboard."""
    test_page_path = FRONTEND_DIR / "api_test.html"
    if test_page_path.exists():
        return FileResponse(str(test_page_path))
    raise HTTPException(status_code=404, detail="Test page not found")

@app.get("/login.html")
async def login_page():
    """Serve Login Page"""
    login_path = FRONTEND_DIR / "login.html"
    if login_path.exists():
        return FileResponse(str(login_path))
    return FileResponse(str(Path(__file__).parent / "static" / "login.html")) # Fallback

# --- Editor API Endpoints (File-based) ---

@app.get("/api/ports")
async def list_editor_ports():
    """List all available ports for editing (File-based)."""
    try:
        ports = port_manager.list_ports()
        return {
            "success": True,
            "count": len(ports),
            "ports": ports
        }
    except Exception as e:
        logger.error(f"Editor: Error listing ports: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/port/{locode}")
async def get_editor_port(locode: str):
    """Get specific port GeoJSON data for editing."""
    port_data = port_manager.get_port(locode)
    
    if port_data is None:
        raise HTTPException(status_code=404, detail=f"Port {locode} not found")
    
    # Ensure features array exists
    if isinstance(port_data, dict) and 'features' not in port_data:
        port_data['features'] = []
    
    return {
        "success": True,
        "locode": locode,
        "data": port_data
    }

@app.post("/api/port/{locode}/boundary")
@limiter.limit("10/minute")
async def save_port_boundary(
    request: Request, 
    locode: str, 
    boundary_data: PortBoundaryData,
    current_user: dict = Depends(get_current_user)
):
    """Save port with boundary polygon."""
    try:
        success = port_manager.save_port_with_boundary(locode, boundary_data.geojson)
        
        if success:
            logger.info(f"Editor: Saved boundary for {locode}")
            return {
                "success": True,
                "message": f"Boundary saved for port {locode}",
                "output_path": str(OUTPUT_DIR / f"{locode}.geojson")
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to save boundary")
    except Exception as e:
        logger.error(f"Editor: Error saving boundary for {locode}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stats")
async def get_editor_stats():
    """Get statistics about file-based ports."""
    try:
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
    except Exception as e:
        logger.error(f"Editor: Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# --- Database API v0 Endpoints ---

@app.get("/api/v0/port_find", response_model=List[PortResponse])
@limiter.limit("20/minute")
def port_find(
    request: Request,
    name: str,
    fuzzy: int = 0,
    db: Session = Depends(get_db)
):
    """Legacy endpoint for finding ports by name"""
    return search_ports_by_name(
        db,
        name=name,
        fuzzy=bool(fuzzy)
    )


@app.get("/api/v0/ports", response_model=PortListResponse)
@limiter.limit("20/minute")
def list_ports(
    request: Request,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """List ports with pagination"""
    ports, total = get_ports_paginated(db, page, page_size)
    
    total_pages = (total + page_size - 1) // page_size
    
    return {
        "data": ports,
        "pagination": {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages
        }
    }


@app.get("/api/v0/ports/{port_id}", response_model=PortDetailResponse)
@limiter.limit("50/minute")
def get_port(
    request: Request,
    port_id: str,
    db: Session = Depends(get_db)
):
    """Get detailed information for a specific port"""
    port = get_port_by_id(db, port_id)
    if not port:
        raise HTTPException(status_code=404, detail="Port not found")
    return port


@app.get("/api/v0/ports/country/{country}", response_model=PortListResponse)
@limiter.limit("20/minute")
def list_ports_by_country(
    request: Request,
    country: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """List ports filtered by country"""
    ports, total = get_ports_by_country(db, country, page, page_size)
    
    total_pages = (total + page_size - 1) // page_size
    
    return {
        "data": ports,
        "pagination": {
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages
        }
    }


@app.get("/api/v0/ports/data/statistics", response_model=PortStatisticsResponse)
@limiter.limit("10/minute")
def get_statistics(
    request: Request,
    db: Session = Depends(get_db)
):
    """Get aggregated port statistics"""
    return get_port_statistics(db)


@app.get("/api/v0/ports/data/geometry", response_model=List[PortGeometryResponse])
@limiter.limit("20/minute")
def get_geometry_ports(
    request: Request,
    limit: int = Query(100, ge=1, le=5000),
    db: Session = Depends(get_db)
):
    """Get ports that have geometry data"""
    return get_ports_with_geometry(db, limit)


@app.get("/visualization")
async def visualization_page():
    """Serve the Port Database Visualization Page."""
    viz_page_path = FRONTEND_DIR / "port_visualization.html"
    if viz_page_path.exists():
        return FileResponse(str(viz_page_path))
    # Fallback to local static if exists
    local_viz = Path(__file__).parent / "static" / "port_visualization.html" 
    if local_viz.exists():
        return FileResponse(str(local_viz))
    raise HTTPException(status_code=404, detail="Visualization page not found")


@app.get("/analytics")
async def analytics_page():
    """Serve Analytics Page."""
    path = FRONTEND_DIR / "analytics.html"
    if path.exists():
        return FileResponse(str(path))
    raise HTTPException(status_code=404, detail="Analytics page not found")


@app.get("/api/v0/ports/search/advanced", response_model=List[PortDetailResponse])
@limiter.limit("20/minute")
def search_ports(
    request: Request,
    q: str,
    country: Optional[str] = None,
    state: Optional[str] = None,
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Advanced multi-field search"""
    from port_service_extended import search_ports_advanced
    return search_ports_advanced(db, q, country, state, limit)


@app.put("/api/v0/ports/{port_id}", response_model=PortDetailResponse)
@limiter.limit("10/minute")
def update_port(
    request: Request,
    port_id: str,
    update_data: PortMetadataUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Update port metadata"""
    from port_service_extended import update_port_metadata
    
    updated_port = update_port_metadata(db, port_id, update_data.model_dump(exclude_unset=True))
    if not updated_port:
        raise HTTPException(status_code=404, detail="Port not found")
        
    return updated_port


@app.put("/api/v0/ports/{port_id}/boundary", response_model=PortDetailResponse)
@limiter.limit("10/minute")
def update_boundary(
    request: Request,
    port_id: str,
    boundary_update: PortBoundaryUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Update port boundary geometry"""
    from port_service_extended import update_port_boundary
    
    updated_port = update_port_boundary(db, port_id, boundary_update.geojson)
    if not updated_port:
        raise HTTPException(status_code=404, detail="Port not found")
        
    return updated_port


# --- Maritime Data API Endpoints ---

from maritime_service import (
    get_all_straits,
    get_strait_by_name,
    get_all_coastlines,
    get_coastline_by_country,
    get_all_maritime_zones,
    get_maritime_zones_by_territory,
    get_maritime_statistics
)
from schemas import (
    StraitResponse,
    CoastlineResponse,
    MaritimeZoneResponse,
    MaritimeDataStatistics
)


@app.get("/api/v0/straits")
@limiter.limit("20/minute")
def list_straits(
    request: Request,
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """Get all straits"""
    straits = get_all_straits(db, limit)
    # Manually convert to serializable dicts
    return [
        {
            "strait_id": str(s.strait_id),
            "name": s.name,
            "region": s.region,
            "num_points": s.num_points,
            "geojson": s.geojson,
            "meta_info": s.meta_info
        } for s in straits
    ]


@app.get("/api/v0/straits/{name}", response_model=StraitResponse)
@limiter.limit("50/minute")
def get_strait(
    request: Request,
    name: str,
    db: Session = Depends(get_db)
):
    """Get specific strait by name"""
    strait = get_strait_by_name(db, name)
    if not strait:
        raise HTTPException(status_code=404, detail=f"Strait {name} not found")
    return strait


@app.get("/api/v0/coastlines")
@limiter.limit("20/minute")
def list_coastlines(
    request: Request,
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Get all coastlines"""
    coastlines = get_all_coastlines(db, limit)
    return [
        {
            "coastline_id": str(c.coastline_id),
            "country": c.country,
            "region": c.region,
            "geojson": c.geojson
        } for c in coastlines
    ]


@app.get("/api/v0/coastlines/{country}", response_model=CoastlineResponse)
@limiter.limit("50/minute")
def get_coastline(
    request: Request,
    country: str,
    db: Session = Depends(get_db)
):
    """Get coastline by country"""
    coastline = get_coastline_by_country(db, country)
    if not coastline:
        raise HTTPException(status_code=404, detail=f"Coastline for {country} not found")
    return coastline


@app.get("/api/v0/maritime-zones")
@limiter.limit("20/minute")
def list_maritime_zones(
    request: Request,
    zone_type: Optional[str] = Query(None, description="Filter by zone type: 12nm_territorial, 24nm_contiguous, eez, fao_fishing"),
    limit: int = Query(300, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get maritime zones, optionally filtered by type"""
    zones = get_all_maritime_zones(db, zone_type=zone_type, limit=limit)
    return [
        {
            "zone_id": str(z.zone_id),
            "zone_type": z.zone_type,
            "territory": z.territory,
            "area_km2": z.area_km2,
            "properties": z.properties,
            "geojson": z.geojson
        } for z in zones
    ]


@app.get("/api/v0/maritime-zones/territory/{territory}", response_model=List[MaritimeZoneResponse])
@limiter.limit("20/minute")
def get_zones_by_territory(
    request: Request,
    territory: str,
    db: Session = Depends(get_db)
):
    """Get all maritime zones for a specific territory"""
    zones = get_maritime_zones_by_territory(db, territory)
    return zones


@app.get("/api/v0/maritime-statistics", response_model=MaritimeDataStatistics)
@limiter.limit("10/minute")
def get_maritime_stats(
    request: Request,
    db: Session = Depends(get_db)
):
    """Get statistics about maritime data"""
    stats = get_maritime_statistics(db)
    return stats
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

