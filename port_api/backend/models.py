from sqlalchemy import Column, Text, Date, TIMESTAMP, Float, Integer
from sqlalchemy.dialects.postgresql import UUID, JSONB
from geoalchemy2 import Geometry
from .database import Base
from datetime import datetime


class Port(Base):
    __tablename__ = "ports"

    # Primary key
    port_id = Column(UUID(as_uuid=True), primary_key=True)
    
    # Core port information
    un_locode = Column(Text, nullable=False, unique=True)
    port_name = Column(Text)
    also_known_as = Column(Text)
    
    # Location information
    location = Column(Text)
    state = Column(Text)
    country = Column(Text)
    nav_area = Column(Text)
    
    # Administrative information
    opened_in = Column(Text)
    constructed_by = Column(Text)
    operated_by = Column(Text)
    owned_by = Column(Text)
    chairman = Column(Text)
    
    # Reference information
    publication = Column(Text)
    standard_nautical_chart = Column(Text)
    digital_nautical_chart = Column(Text)
    iho_s57_enc = Column(Text)
    
    # Boundary information
    boundary_completed = Column(Text)
    boundary_ref_id = Column(Text)
    
    # Port specifications - Depths and dimensions
    tidal_range = Column(Text)
    entrance_width = Column(Text)
    channel_depth = Column(Text)
    anchorage_depth = Column(Text)
    cargo_pier_depth = Column(Text)
    oil_terminal_depth = Column(Text)
    lng_terminal_depth = Column(Text)
    
    # Vessel limits
    max_vessel_length = Column(Text)
    max_vessel_beam = Column(Text)
    max_vessel_draft = Column(Text)
    
    # Port characteristics
    type_of_harbor = Column(Text)
    size_of_harbor = Column(Text)
    land_area = Column(Text)
    available_berths = Column(Text)
    wharfs = Column(Text)
    
    # Trade information
    main_trades = Column(Text)
    major_exports = Column(Text)
    major_imports = Column(Text)
    
    # Source metadata
    source_name = Column(Text)
    source_url = Column(Text)
    source_date = Column(Date)
    updates_source_urls = Column(Text)
    
    # Geographic data
    center_geom = Column(Geometry('POINT', srid=4326))
    boundary_geom = Column(Geometry('MULTIPOLYGON', srid=4326))
    geojson = Column(JSONB, nullable=False)
    
    # Timestamps
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)


class Strait(Base):
    __tablename__ = "straits"
    
    strait_id = Column(UUID(as_uuid=True), primary_key=True)
    name = Column(Text, nullable=False)
    region = Column(Text)
    num_points = Column(Integer)
    geometry = Column(Geometry('MULTIPOLYGON', srid=4326))
    geojson = Column(JSONB, nullable=False)
    meta_info = Column("metadata", JSONB)  # Map DB column 'metadata' to property 'meta_info'
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)


class Coastline(Base):
    __tablename__ = "coastlines"
    
    coastline_id = Column(UUID(as_uuid=True), primary_key=True)
    country = Column(Text, nullable=False)
    region = Column(Text)
    geometry = Column(Geometry('MULTIPOLYGON', srid=4326))
    geojson = Column(JSONB, nullable=False)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)


class MaritimeZone(Base):
    __tablename__ = "maritime_zones"
    
    zone_id = Column(UUID(as_uuid=True), primary_key=True)
    zone_type = Column(Text, nullable=False)
    territory = Column(Text)
    area_km2 = Column(Float)
    geometry = Column(Geometry('MULTIPOLYGON', srid=4326))
    properties = Column(JSONB)
    geojson = Column(JSONB, nullable=False)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

