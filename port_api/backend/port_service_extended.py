from sqlalchemy.orm import Session
from sqlalchemy import func, or_, and_
from models import Port
from schemas import CountryStatistics, StateStatistics
from typing import List, Optional, Tuple
import time
from monitoring import get_metrics
from logging_config import get_logger

logger = get_logger()


def get_port_by_id(db: Session, port_id: str) -> Optional[Port]:
    """
    Retrieve a single port by its ID
    
    Args:
        db: Database session
        port_id: Port UUID
        
    Returns:
        Port object or None
    """
    start_time = time.time()
    try:
        port = db.query(Port).filter(Port.port_id == port_id).first()
        
        query_time_ms = (time.time() - start_time) * 1000
        get_metrics().record_db_query(query_time_ms)
        
        if port:
            logger.debug(f"Retrieved port: {port.port_name} ({port_id})")
        else:
            logger.warning(f"Port not found: {port_id}")
            
        return port
    except Exception as e:
        query_time_ms = (time.time() - start_time) * 1000
        get_metrics().record_db_query(query_time_ms, error=True)
        logger.error(f"Error retrieving port {port_id}: {str(e)}", exc_info=True)
        raise


def get_ports_paginated(
    db: Session, 
    page: int = 1, 
    page_size: int = 20
) -> Tuple[List[Port], int]:
    """
    Retrieve ports with pagination
    
    Args:
        db: Database session
        page: Page number (1-indexed)
        page_size: Number of items per page
        
    Returns:
        Tuple of (port list, total count)
    """
    start_time = time.time()
    try:
        # Get total count
        total = db.query(func.count(Port.port_id)).scalar()
        
        # Get paginated results
        offset = (page - 1) * page_size
        ports = db.query(Port).offset(offset).limit(page_size).all()
        
        query_time_ms = (time.time() - start_time) * 1000
        get_metrics().record_db_query(query_time_ms)
        
        logger.debug(f"Retrieved {len(ports)} ports (page {page}, total {total})")
        
        return ports, total
    except Exception as e:
        query_time_ms = (time.time() - start_time) * 1000
        get_metrics().record_db_query(query_time_ms, error=True)
        logger.error(f"Error retrieving paginated ports: {str(e)}", exc_info=True)
        raise


def get_ports_by_country(
    db: Session, 
    country: str,
    page: int = 1,
    page_size: int = 50
) -> Tuple[List[Port], int]:
    """
    Retrieve ports filtered by country
    
    Args:
        db: Database session
        country: Country name
        page: Page number (1-indexed)
        page_size: Number of items per page
        
    Returns:
        Tuple of (port list, total count)
    """
    start_time = time.time()
    try:
        # Get total count for this country
        total = db.query(func.count(Port.port_id)).filter(
            func.lower(Port.country) == country.lower()
        ).scalar()
        
        # Get paginated results
        offset = (page - 1) * page_size
        ports = db.query(Port).filter(
            func.lower(Port.country) == country.lower()
        ).offset(offset).limit(page_size).all()
        
        query_time_ms = (time.time() - start_time) * 1000
        get_metrics().record_db_query(query_time_ms)
        
        logger.debug(f"Retrieved {len(ports)} ports for country '{country}' (total {total})")
        
        return ports, total
    except Exception as e:
        query_time_ms = (time.time() - start_time) * 1000
        get_metrics().record_db_query(query_time_ms, error=True)
        logger.error(f"Error retrieving ports for country {country}: {str(e)}", exc_info=True)
        raise


def get_ports_with_geometry(db: Session, limit: int = 100) -> List[Port]:
    """
    Retrieve ports that have valid geometry data
    
    Args:
        db: Database session
        limit: Maximum number of ports to return
        
    Returns:
        List of ports with geometry
    """
    start_time = time.time()
    try:
        ports = db.query(Port).filter(
            Port.center_geom.isnot(None)
        ).limit(limit).all()
        
        query_time_ms = (time.time() - start_time) * 1000
        get_metrics().record_db_query(query_time_ms)
        
        logger.debug(f"Retrieved {len(ports)} ports with geometry")
        
        return ports
    except Exception as e:
        query_time_ms = (time.time() - start_time) * 1000
        get_metrics().record_db_query(query_time_ms, error=True)
        logger.error(f"Error retrieving ports with geometry: {str(e)}", exc_info=True)
        raise


def get_port_statistics(db: Session) -> dict:
    """
    Get aggregated statistics about ports
    
    Args:
        db: Database session
        
    Returns:
        Dictionary with statistics
    """
    start_time = time.time()
    try:
        # Total ports
        total_ports = db.query(func.count(Port.port_id)).scalar()
        
        # Ports by country
        ports_by_country = db.query(
            Port.country,
            func.count(Port.port_id).label('count')
        ).filter(
            Port.country.isnot(None)
        ).group_by(Port.country).order_by(func.count(Port.port_id).desc()).all()
        
        # Ports by state
        ports_by_state = db.query(
            Port.state,
            Port.country,
            func.count(Port.port_id).label('count')
        ).filter(
            Port.state.isnot(None)
        ).group_by(Port.state, Port.country).order_by(func.count(Port.port_id).desc()).limit(20).all()
        
        # Ports with geometry
        ports_with_geometry = db.query(func.count(Port.port_id)).filter(
            Port.center_geom.isnot(None)
        ).scalar()
        
        # Ports with boundary
        ports_with_boundary = db.query(func.count(Port.port_id)).filter(
            Port.boundary_geom.isnot(None)
        ).scalar()
        
        query_time_ms = (time.time() - start_time) * 1000
        get_metrics().record_db_query(query_time_ms)
        
        logger.debug(f"Retrieved statistics for {total_ports} ports")
        
        return {
            "total_ports": total_ports,
            "ports_by_country": [
                {"country": country, "count": count} 
                for country, count in ports_by_country
            ],
            "ports_by_state": [
                {"state": state, "country": country, "count": count}
                for state, country, count in ports_by_state
            ],
            "ports_with_geometry": ports_with_geometry,
            "ports_with_boundary": ports_with_boundary
        }
    except Exception as e:
        query_time_ms = (time.time() - start_time) * 1000
        get_metrics().record_db_query(query_time_ms, error=True)
        logger.error(f"Error retrieving port statistics: {str(e)}", exc_info=True)
        raise


def search_ports_advanced(
    db: Session,
    query: str,
    country: Optional[str] = None,
    state: Optional[str] = None,
    limit: int = 50
) -> List[Port]:
    """
    Advanced multi-field search for ports
    
    Args:
        db: Database session
        query: Search term
        country: Optional country filter
        state: Optional state filter
        limit: Maximum results
        
    Returns:
        List of matching ports
    """
    start_time = time.time()
    try:
        # Build search filters
        search_filters = [
            Port.port_name.ilike(f"%{query}%"),
            Port.un_locode.ilike(f"%{query}%"),
            Port.also_known_as.ilike(f"%{query}%"),
            Port.location.ilike(f"%{query}%")
        ]
        
        # Start with OR search across multiple fields
        filters = [or_(*search_filters)]
        
        # Add country filter if provided
        if country:
            filters.append(func.lower(Port.country) == country.lower())
        
        # Add state filter if provided
        if state:
            filters.append(func.lower(Port.state) == state.lower())
        
        # Execute query
        ports = db.query(Port).filter(and_(*filters)).limit(limit).all()
        
        query_time_ms = (time.time() - start_time) * 1000
        get_metrics().record_db_query(query_time_ms)
        
        logger.debug(f"Advanced search found {len(ports)} ports for query '{query}'")
        
        return ports
    except Exception as e:
        query_time_ms = (time.time() - start_time) * 1000
        get_metrics().record_db_query(query_time_ms, error=True)
        logger.error(f"Error in advanced port search: {str(e)}", exc_info=True)
        raise


def update_port_boundary(db: Session, port_id: str, geojson_data: dict) -> Optional[Port]:
    """
    Update port boundary geometry
    
    Args:
        db: Database session
        port_id: Port UUID
        geojson_data: New GeoJSON data (FeatureCollection)
        
    Returns:
        Updated Port object or None if not found
    """
    start_time = time.time()
    try:
        port = db.query(Port).filter(Port.port_id == port_id).first()
        if not port:
            return None
            
        # Update JSONB column
        port.geojson = geojson_data
        port.boundary_completed = "Yes"
        port.updated_at = func.now()
        
        # Extract polygon for PostGIS geometry column
        # We need to find the Polygon/MultiPolygon in the FeatureCollection
        import json
        
        boundary_feature = None
        if geojson_data.get('type') == 'FeatureCollection':
            for feature in geojson_data.get('features', []):
                geom_type = feature.get('geometry', {}).get('type')
                if geom_type in ['Polygon', 'MultiPolygon']:
                    boundary_feature = feature
                    break
        elif geojson_data.get('type') == 'Feature':
            geom_type = geojson_data.get('geometry', {}).get('type')
            if geom_type in ['Polygon', 'MultiPolygon']:
                boundary_feature = geojson_data
                
        if boundary_feature:
            # Convert geometry dict to string for PostGIS function
            geom_json = json.dumps(boundary_feature['geometry'])
            # Update boundary_geom using ST_GeomFromGeoJSON
            port.boundary_geom = func.ST_SetSRID(func.ST_GeomFromGeoJSON(geom_json), 4326)
            
        db.commit()
        db.refresh(port)
        
        query_time_ms = (time.time() - start_time) * 1000
        get_metrics().record_db_query(query_time_ms)
        
        logger.info(f"Updated boundary for port: {port.port_name} ({port_id})")
        return port
        
    except Exception as e:
        db.rollback()
        query_time_ms = (time.time() - start_time) * 1000
        get_metrics().record_db_query(query_time_ms, error=True)
        logger.error(f"Error updating port boundary {port_id}: {str(e)}", exc_info=True)
        raise


def update_port_metadata(db: Session, port_id: str, update_data: dict) -> Optional[Port]:
    """
    Update port metadata (all columns)
    
    Args:
        db: Database session
        port_id: Port UUID
        update_data: Dictionary of fields to update
        
    Returns:
        Updated Port object or None if not found
    """
    start_time = time.time()
    try:
        port = db.query(Port).filter(Port.port_id == port_id).first()
        if not port:
            return None
            
        # Update fields dynamically
        for key, value in update_data.items():
            if hasattr(port, key) and key not in ['port_id', 'geojson', 'boundary_geom', 'center_geom', 'created_at', 'updated_at']:
                setattr(port, key, value)
        
        port.updated_at = func.now()
        
        db.commit()
        db.refresh(port)
        
        query_time_ms = (time.time() - start_time) * 1000
        get_metrics().record_db_query(query_time_ms)
        
        logger.info(f"Updated metadata for port: {port.port_name} ({port_id})")
        return port
        
    except Exception as e:
        db.rollback()
        query_time_ms = (time.time() - start_time) * 1000
        get_metrics().record_db_query(query_time_ms, error=True)
        logger.error(f"Error updating port metadata {port_id}: {str(e)}", exc_info=True)
        raise
