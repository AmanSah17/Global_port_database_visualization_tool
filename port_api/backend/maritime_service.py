"""
Service functions for maritime data (straits, coastlines, maritime zones).
"""

from sqlalchemy.orm import Session
from typing import List, Optional
from backend.models import Strait, Coastline, MaritimeZone
import logging

logger = logging.getLogger(__name__)


def get_all_straits(db: Session, limit: int = 100) -> List[Strait]:
    """Retrieve all straits"""
    return db.query(Strait).limit(limit).all()


def get_strait_by_name(db: Session, name: str) -> Optional[Strait]:
    """Get strait by name"""
    return db.query(Strait).filter(Strait.name == name).first()


def get_all_coastlines(db: Session, limit: int = 10) -> List[Coastline]:
    """Retrieve all coastlines"""
    return db.query(Coastline).limit(limit).all()


def get_coastline_by_country(db: Session, country: str) -> Optional[Coastline]:
    """Get coastline by country"""
    return db.query(Coastline).filter(Coastline.country == country).first()


def get_all_maritime_zones(db: Session, zone_type: Optional[str] = None, limit: int = 300) -> List[MaritimeZone]:
    """
    Retrieve maritime zones, optionally filtered by type.
    zone_type can be: '12nm_territorial', '24nm_contiguous', 'eez', 'fao_fishing'
    """
    query = db.query(MaritimeZone)
    if zone_type:
        query = query.filter(MaritimeZone.zone_type == zone_type)
    return query.limit(limit).all()


def get_maritime_zones_by_territory(db: Session, territory: str) -> List[MaritimeZone]:
    """Get all maritime zones for a specific territory"""
    return db.query(MaritimeZone).filter(MaritimeZone.territory.ilike(f"%{territory}%")).all()


def get_maritime_statistics(db: Session) -> dict:
    """Get statistics about maritime data"""
    from sqlalchemy import func
    
    total_straits = db.query(func.count(Strait.strait_id)).scalar()
    total_coastlines = db.query(func.count(Coastline.coastline_id)).scalar()
    total_zones = db.query(func.count(MaritimeZone.zone_id)).scalar()
    
    # Count zones by type
    zones_by_type = db.query(
        MaritimeZone.zone_type,
        func.count(MaritimeZone.zone_id)
    ).group_by(MaritimeZone.zone_type).all()
    
    return {
        "total_straits": total_straits,
        "total_coastlines": total_coastlines,
        "total_maritime_zones": total_zones,
        "zones_by_type": {zone_type: count for zone_type, count in zones_by_type}
    }
