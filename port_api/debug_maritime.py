"""Debug maritime service and models"""
import sys
sys.path.insert(0, 'f:\\DeepDarshak_Global_ports_database_\\Indian_Ports_detailed_visualization\\port_api')

from backend.database import SessionLocal
from backend.models import Strait, Coastline, MaritimeZone

db = SessionLocal()

try:
    # Test straits
    print("Testing Straits...")
    straits = db.query(Strait).limit(2).all()
    print(f"✅ Found {len(straits)} straits")
    if straits:
        s = straits[0]
        print(f"  - Name: {s.name}")
        print(f"  - Has geojson: {s.geojson != None}")
        print(f"  - geojson type: {type(s.geojson)}")
    
    print("\nTesting Coast lines...")
    coastlines = db.query(Coastline).limit(1).all()
    print(f"✅ Found {len(coastlines)} coastlines")
    
    print("\nTesting Maritime Zones...")
    zones = db.query(MaritimeZone).limit(5).all()
    print(f"✅ Found {len(zones)} zones")
    if zones:
        print(f"  - First zone type: {zones[0].zone_type}")
    
    print("\n✅ Database queries work!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()
