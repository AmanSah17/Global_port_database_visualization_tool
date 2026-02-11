import os
from dotenv import load_dotenv, find_dotenv

# Force load .env before anything else
dotenv_path = find_dotenv(usecwd=True)
print(f"Loading .env from: {dotenv_path}")
load_dotenv(dotenv_path, override=True)

import sys
# Add current directory to sys.path to ensure imports work
sys.path.append(os.getcwd())

from sqlalchemy import text
from backend.database import SessionLocal, engine
from backend.models import Port
from backend.schemas import PortGeometryResponse

def test_connection():
    print(f"Testing SQLAlchemy Connection to: {engine.url}")
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("SQLAlchemy Connection: SUCCESS")
    except Exception as e:
        print(f"SQLAlchemy Connection: FAILED - {e}")
        return False
    return True

def validate_schema():
    db = SessionLocal()
    try:
        # Check if table exists and has data
        result = db.execute(text("SELECT count(*) FROM ports"))
        count = result.scalar()
        print(f"Total ports in DB: {count}")

        port = db.query(Port).filter(Port.center_geom.isnot(None)).first()
        if not port:
            print("No ports with geometry found to validate.")
            return

        print(f"Validating Port: {port.port_name} ({port.un_locode})")
        
        # Test Pydantic validation
        try:
            # We need to ensure the DB model attributes match what Pydantic expects
            # Pydantic's from_attributes=True (orm_mode) handles this, but let's verify
            pydantic_port = PortGeometryResponse.model_validate(port)
            print("Schema Validation: SUCCESS")
            # print(pydantic_port.model_dump_json(indent=2)) # verbose
        except Exception as e:
            print(f"Schema Validation: FAILED - {e}")
            # print details
            import traceback
            traceback.print_exc()

    except Exception as e:
        print(f"Database Query Failed: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    if test_connection():
        validate_schema()
