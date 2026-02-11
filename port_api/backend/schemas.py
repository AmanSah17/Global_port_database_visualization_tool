from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from uuid import UUID


class PortResponse(BaseModel):
    """Basic port response for list endpoints"""
    port_id: UUID | str | None
    port_name: str | None
    un_locode: str | None
    country: str | None

    class Config:
        from_attributes = True


class PortDetailResponse(BaseModel):
    """Comprehensive port information response"""
    # Core information
    port_id: UUID | str | None
    un_locode: str | None
    port_name: str | None
    also_known_as: str | None
    
    # Location
    location: str | None
    state: str | None
    country: str | None
    nav_area: str | None
    
    # Administrative
    opened_in: str | None
    constructed_by: str | None
    operated_by: str | None
    owned_by: str | None
    chairman: str | None
    
    # References
    publication: str | None
    standard_nautical_chart: str | None
    digital_nautical_chart: str | None
    iho_s57_enc: str | None
    
    # Boundary
    boundary_completed: str | None
    boundary_ref_id: str | None
    
    # Specifications
    tidal_range: str | None
    entrance_width: str | None
    channel_depth: str | None
    anchorage_depth: str | None
    cargo_pier_depth: str | None
    oil_terminal_depth: str | None
    lng_terminal_depth: str | None
    
    # Vessel limits
    max_vessel_length: str | None
    max_vessel_beam: str | None
    max_vessel_draft: str | None
    
    # Port characteristics
    type_of_harbor: str | None
    size_of_harbor: str | None
    land_area: str | None
    available_berths: str | None
    wharfs: str | None
    
    # Trade
    main_trades: str | None
    major_exports: str | None
    major_imports: str | None
    
    # Source
    source_name: str | None
    source_url: str | None
    source_date: date | None
    updates_source_urls: str | None
    
    # Metadata
    created_at: datetime | None
    updated_at: datetime | None
    
    # Geometry
    geojson: Dict[str, Any] | None
    
    class Config:
        from_attributes = True


class PortGeometryResponse(BaseModel):
    """Port with geometry data"""
    port_id: UUID | str | None
    port_name: str | None
    un_locode: str | None
    country: str | None
    geojson: Dict[str, Any] | None
    
    class Config:
        from_attributes = True


class PaginationMetadata(BaseModel):
    """Pagination metadata"""
    total: int
    page: int
    page_size: int
    total_pages: int


class PortListResponse(BaseModel):
    """Paginated port list response"""
    data: List[PortResponse]
    pagination: PaginationMetadata


class CountryStatistics(BaseModel):
    """Port count by country"""
    country: str
    count: int


class StateStatistics(BaseModel):
    """Port count by state"""
    state: str
    country: str
    count: int


class PortStatisticsResponse(BaseModel):
    """Aggregated port statistics"""
    total_ports: int
    ports_by_country: List[CountryStatistics]
    ports_by_state: List[StateStatistics]
    ports_with_geometry: int
    ports_with_boundary: int


class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: datetime
    database_connected: bool
    version: str
    uptime_seconds: float


class PortBoundaryUpdate(BaseModel):
    """Schema for updating port boundary"""
    geojson: Dict[str, Any]


class PortMetadataUpdate(BaseModel):
    """Schema for updating port metadata"""
    port_name: Optional[str] = None
    un_locode: Optional[str] = None
    also_known_as: Optional[str] = None
    location: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    nav_area: Optional[str] = None
    opened_in: Optional[str] = None
    constructed_by: Optional[str] = None
    operated_by: Optional[str] = None
    owned_by: Optional[str] = None
    chairman: Optional[str] = None
    publication: Optional[str] = None
    standard_nautical_chart: Optional[str] = None
    digital_nautical_chart: Optional[str] = None
    iho_s57_enc: Optional[str] = None
    boundary_completed: Optional[str] = None
    boundary_ref_id: Optional[str] = None
    tidal_range: Optional[str] = None
    entrance_width: Optional[str] = None
    channel_depth: Optional[str] = None
    anchorage_depth: Optional[str] = None
    cargo_pier_depth: Optional[str] = None
    oil_terminal_depth: Optional[str] = None
    lng_terminal_depth: Optional[str] = None
    max_vessel_length: Optional[str] = None
    max_vessel_beam: Optional[str] = None
    max_vessel_draft: Optional[str] = None
    type_of_harbor: Optional[str] = None
    size_of_harbor: Optional[str] = None
    land_area: Optional[str] = None
    available_berths: Optional[str] = None
    wharfs: Optional[str] = None
    main_trades: Optional[str] = None
    major_exports: Optional[str] = None
    major_imports: Optional[str] = None
    source_name: Optional[str] = None
    source_url: Optional[str] = None
    source_date: Optional[date] = None
    updates_source_urls: Optional[str] = None


# Maritime Data Schemas

class StraitResponse(BaseModel):
    """Strait data with geometry"""
    strait_id: UUID | str
    name: str
    region: str | None
    num_points: int | None
    geojson: Dict[str, Any]
    meta_info: Dict[str, Any] | None  # Renamed from metadata
    
    class Config:
        from_attributes = True


class CoastlineResponse(BaseModel):
    """Coastline data with geometry"""
    coastline_id: UUID | str
    country: str
    region: str | None
    geojson: Dict[str, Any]
    
    class Config:
        from_attributes = True


class MaritimeZoneResponse(BaseModel):
    """Maritime zone data with geometry"""
    zone_id: UUID | str
    zone_type: str
    territory: str | None
    area_km2: float | None
    properties: Dict[str, Any] | None
    geojson: Dict[str, Any]
    
    class Config:
        from_attributes = True


class MaritimeDataStatistics(BaseModel):
    """Statistics for maritime data"""
    total_straits: int
    total_coastlines: int
    total_maritime_zones: int
    zones_by_type: Dict[str, int]

