"""
Database schema creation for maritime data tables.
Creates tables for straits, coastlines, and maritime zones.
Run this script to initialize the maritime data schema.
"""

import os
import psycopg2
from dotenv import load_dotenv

# Load environment variables
load_dotenv(override=True)

def get_connection():
    return psycopg2.connect(
        dbname=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASS'),
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT')
    )

def create_maritime_tables():
    """Create all maritime-related tables"""
    
    CREATE_STRAITS_TABLE = """
    CREATE TABLE IF NOT EXISTS straits (
        strait_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
        name TEXT NOT NULL,
        region TEXT,
        num_points INTEGER,
        geometry GEOMETRY(MultiPolygon, 4326),
        geojson JSONB NOT NULL,
        metadata JSONB,
        created_at TIMESTAMP DEFAULT now(),
        updated_at TIMESTAMP DEFAULT now()
    );
    CREATE INDEX IF NOT EXISTS idx_straits_geom ON straits USING GIST(geometry);
    CREATE INDEX IF NOT EXISTS idx_straits_name ON straits(name);
    """
    
    CREATE_COASTLINES_TABLE = """
    CREATE TABLE IF NOT EXISTS coastlines (
        coastline_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
        country TEXT NOT NULL,
        region TEXT,
        geometry GEOMETRY(MultiPolygon, 4326),
        geojson JSONB NOT NULL,
        created_at TIMESTAMP DEFAULT now(),
        updated_at TIMESTAMP DEFAULT now()
    );
    CREATE INDEX IF NOT EXISTS idx_coastlines_geom ON coastlines USING GIST(geometry);
    CREATE INDEX IF NOT EXISTS idx_coastlines_country ON coastlines(country);
    """
    
    CREATE_MARITIME_ZONES_TABLE = """
    CREATE TABLE IF NOT EXISTS maritime_zones (
        zone_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
        zone_type TEXT NOT NULL,
        territory TEXT,
        area_km2 FLOAT,
        geometry GEOMETRY(MultiPolygon, 4326),
        properties JSONB,
        geojson JSONB NOT NULL,
        created_at TIMESTAMP DEFAULT now(),
        updated_at TIMESTAMP DEFAULT now()
    );
    CREATE INDEX IF NOT EXISTS idx_maritime_zones_geom ON maritime_zones USING GIST(geometry);
    CREATE INDEX IF NOT EXISTS idx_maritime_zones_type ON maritime_zones(zone_type);
    CREATE INDEX IF NOT EXISTS idx_maritime_zones_territory ON maritime_zones(territory);
    """
    
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        # Ensure PostGIS and UUID extensions
        print("Ensuring PostGIS and UUID extensions...")
        cur.execute("CREATE EXTENSION IF NOT EXISTS postgis;")
        cur.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp";')
        
        # Create straits table
        print("Creating straits table...")
        cur.execute(CREATE_STRAITS_TABLE)
        
        # Create coastlines table
        print("Creating coastlines table...")
        cur.execute(CREATE_COASTLINES_TABLE)
        
        # Create maritime zones table
        print("Creating maritime_zones table...")
        cur.execute(CREATE_MARITIME_ZONES_TABLE)
        
        conn.commit()
        print("✓ All maritime tables created successfully!")
        
        # Verify tables
        cur.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name IN ('straits', 'coastlines', 'maritime_zones')
            ORDER BY table_name;
        """)
        tables = cur.fetchall()
        print(f"\nCreated tables: {[t[0] for t in tables]}")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"Error creating maritime tables: {e}")
        raise

if __name__ == "__main__":
    create_maritime_tables()
