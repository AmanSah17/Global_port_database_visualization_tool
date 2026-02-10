from sqlalchemy.orm import Session
from sqlalchemy import func
from models import Port


def search_ports_by_name(db: Session, name: str, fuzzy: bool):

    name = name.strip()

    if fuzzy:
        # Partial search
        return db.query(Port).filter(
            Port.port_name.ilike(f"%{name}%")
        ).limit(50).all()

    else:
        # Exact match (case insensitive)
        return db.query(Port).filter(
            func.lower(Port.port_name) == name.lower()
        ).limit(50).all()


