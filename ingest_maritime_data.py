"""
Ingest maritime data from GeoJSON files into PostgreSQL database.
Processes straits, coastlines, and maritime zones.
"""

import os
import json
import sys
from pathlib import Path
from dotenv import load_dotenv
import psycopg2
from shapely.geometry import shape, mapping
from shapely import wkb
import logging

# Load environment variables from port_api/.env
load_dotenv(Path(__file__).parent / "port_api" / ".env", override=True)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Paths
BASE_DIR = Path(__file__).parent
MARITIME_BOUNDARIES_DIR = BASE_DIR / "reference_data" / "Maritime_Boundaries_IOR"
CEE_WORLD_DIR = BASE_DIR / "reference_data" / "CEE-World_Maritime_Region_visualization" / "maritime_layers" / "processed_data"

def get_connection():
    return psycopg2.connect(
        dbname=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASS'),
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT')
    )

def geometry_to_wkb(geom_json):
    """Convert GeoJSON geometry to WKB format"""
    geom = shape(geom_json)
    return wkb.dumps(geom, hex=True, srid=4326)

def ingest_straits():
    """Ingest all strait data from Maritime_Boundaries_IOR"""
    straits_dir = MARITIME_BOUNDARIES_DIR / "Straits_boundaries"
    
    if not straits_dir.exists():
        logger.error(f"Straits directory not found: {straits_dir}")
        return
    
    conn = get_connection()
    cur = conn.cursor()
    
    inserted_count = 0
    
    for geojson_file in straits_dir.glob("*.json"):
        try:
            with open(geojson_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if data.get('type') != 'FeatureCollection':
                logger.warning(f"Skipping {geojson_file.name}: Not a FeatureCollection")
                continue
            
            for feature in data.get('features', []):
                name = feature.get('properties', {}).get('name', data.get('name', geojson_file.stem))
                num_points = feature.get('properties', {}).get('num_points')
                geometry = feature.get('geometry')
                metadata = data.get('metadata', {})
                
                if not geometry:
                    logger.warning(f"No geometry for {name}")
                    continue
                
                # Insert into database using ST_GeomFromGeoJSON
                cur.execute("""
                    INSERT INTO straits (name, num_points, geometry, geojson, metadata)
                    VALUES (%s, %s, ST_GeomFromGeoJSON(%s), %s, %s)
                    ON CONFLICT DO NOTHING
                """, (
                    name,
                    int(num_points) if num_points and str(num_points).isdigit() else None,
                    json.dumps(geometry),
                    json.dumps(feature),
                    json.dumps(metadata)
                ))
                
                inserted_count += 1
                logger.info(f"✓ Inserted strait: {name}")
        
        except Exception as e:
            logger.error(f"Error processing {geojson_file.name}: {e}")
            conn.rollback()
            continue
    
    conn.commit()
    cur.close()
    conn.close()
    logger.info(f"Inserted {inserted_count} straits")

def ingest_coastlines():
    """Ingest coastline data"""
    coastline_file = MARITIME_BOUNDARIES_DIR / "Coastline" / "India_coastal_line.json"
    
    if not coastline_file.exists():
        logger.error(f"Coastline file not found: {coastline_file}")
        return
    
    conn = get_connection()
    cur = conn.cursor()
    
    try:
        with open(coastline_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if data.get('type') != 'FeatureCollection':
            logger.error("Coastline file is not a FeatureCollection")
            return
        
        for feature in data.get('features', []):
            geometry = feature.get('geometry')
            
            if not geometry:
                continue
            
            cur.execute("""
                INSERT INTO coastlines (country, region, geometry, geojson)
                VALUES (%s, %s, ST_GeomFromGeoJSON(%s), %s)
                ON CONFLICT DO NOTHING
            """, (
                'India',
                'Indian Ocean Region',
                json.dumps(geometry),
                json.dumps(feature)
            ))
        
        conn.commit()
        logger.info("✓ Inserted India coastline")
    
    except Exception as e:
        logger.error(f"Error processing coastline: {e}")
        conn.rollback()
    
    finally:
        cur.close()
        conn.close()

def ingest_maritime_zones():
    """Ingest maritime zones (EEZ, territorial seas, etc.)"""
    
    zone_files = {
        '12nm_territorial': CEE_WORLD_DIR / '12nm_territorial_sea.geojson',
        '24nm_contiguous': CEE_WORLD_DIR / '24nm_contiguous_zone.geojson',
        'eez': CEE_WORLD_DIR / 'eez.geojson',
        'fao_fishing': CEE_WORLD_DIR / 'fao_fishing_areas.geojson'
    }
    
    conn = get_connection()
    cur = conn.cursor()
    
    total_inserted = 0
    
    for zone_type, zone_file in zone_files.items():
        if not zone_file.exists():
            logger.warning(f"Zone file not found: {zone_file}")
            continue
        
        logger.info(f"Processing {zone_type}...")
        
        try:
            with open(zone_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if data.get('type') != 'FeatureCollection':
                logger.error(f"{zone_type} file is not a FeatureCollection")
                continue
            
            count = 0
            for feature in data.get('features', []):
                geometry = feature.get('geometry')
                properties = feature.get('properties', {})
                
                if not geometry:
                    continue
                
                # Extract territory/name from properties
                territory = properties.get('TERRITORY1') or properties.get('NAME') or properties.get('name') or properties.get('F_AREA')
                area_km2 = properties.get('AREA_KM2')
                
                cur.execute("""
                    INSERT INTO maritime_zones (zone_type, territory, area_km2, geometry, properties, geojson)
                    VALUES (%s, %s, %s, ST_GeomFromGeoJSON(%s), %s, %s)
                    ON CONFLICT DO NOTHING
                """, (
                    zone_type,
                    territory,
                    area_km2,
                    json.dumps(geometry),
                    json.dumps(properties),
                    json.dumps(feature)
                ))
                
                count += 1
            
            conn.commit()
            total_inserted += count
            logger.info(f"✓ Inserted {count} {zone_type} zones")
        
        except Exception as e:
            logger.error(f"Error processing {zone_type}: {e}")
            conn.rollback()
            continue
    
    cur.close()
    conn.close()
    logger.info(f"Total zones inserted: {total_inserted}")

def main():
    logger.info("Starting maritime data ingestion...")
    
    # Ingest straits
    logger.info("\n=== Ingesting Straits ===")
    ingest_straits()
    
    # Ingest coastlines
    logger.info("\n=== Ingesting Coastlines ===")
    ingest_coastlines()
    
    # Ingest maritime zones
    logger.info("\n=== Ingesting Maritime Zones ===")
    ingest_maritime_zones()
    
    logger.info("\n✓ Maritime data ingestion complete!")

if __name__ == "__main__":
    main()
