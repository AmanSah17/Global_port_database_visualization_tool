import os
import json
import math
import logging
from datetime import datetime
from pathlib import Path

import psycopg2
from psycopg2.extras import Json
from shapely.geometry import shape

# --- Config ---
DB_CONN_PARAMS = {
    "dbname": "port_geodata",
    "user": "postgres",
    "password": "Amansah@1717",
    "host": "localhost",
    "port": 5432
}

GEOJSON_DIR = Path("api_ready_geojson")

# --- Logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("port_ingestion")

# --- Database ---
def get_connection():
    return psycopg2.connect(**DB_CONN_PARAMS)

def create_ports_table():
    CREATE_TABLE_SQL = """
    CREATE TABLE IF NOT EXISTS ports (
        port_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),

        un_locode TEXT UNIQUE NOT NULL,
        port_name TEXT,

        also_known_as TEXT,
        opened_in TEXT,
        constructed_by TEXT,
        operated_by TEXT,
        owned_by TEXT,
        location TEXT,
        state TEXT,
        country TEXT,

        nav_area TEXT,
        publication TEXT,
        standard_nautical_chart TEXT,
        digital_nautical_chart TEXT,
        iho_s57_enc TEXT,
        boundary_completed TEXT,
        boundary_ref_id TEXT,

        tidal_range TEXT,
        entrance_width TEXT,
        channel_depth TEXT,
        anchorage_depth TEXT,
        cargo_pier_depth TEXT,
        oil_terminal_depth TEXT,
        lng_terminal_depth TEXT,
        max_vessel_length TEXT,
        max_vessel_beam TEXT,
        max_vessel_draft TEXT,
        type_of_harbor TEXT,
        size_of_harbor TEXT,
        land_area TEXT,
        available_berths TEXT,
        wharfs TEXT,

        chairman TEXT,
        main_trades TEXT,
        major_exports TEXT,
        major_imports TEXT,

        source_name TEXT,
        source_url TEXT,
        source_date DATE,
        updates_source_urls TEXT,

        center_geom GEOMETRY(Point, 4326),
        boundary_geom GEOMETRY(MultiPolygon, 4326),

        geojson JSONB NOT NULL,

        created_at TIMESTAMP DEFAULT now(),
        updated_at TIMESTAMP DEFAULT now()
    );
    """
    
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        # Ensure extensions exist
        cur.execute("CREATE EXTENSION IF NOT EXISTS postgis;")
        cur.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp";')
        
        cur.execute(CREATE_TABLE_SQL)
        conn.commit()
        cur.close()
        conn.close()
        logger.info("Database table 'ports' verified/created.")
    except Exception as e:
        logger.error(f"Error creating table: {e}")
        raise

# --- Logic ---

def sanitize_for_json(obj):
    """
    Recursively replace NaN / inf / -inf with None
    so PostgreSQL JSONB accepts the payload.
    """
    if isinstance(obj, dict):
        return {k: sanitize_for_json(v) for k, v in obj.items()}

    elif isinstance(obj, list):
        return [sanitize_for_json(v) for v in obj]

    elif isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return obj

    return obj

def parse_feature_collection(geojson_obj):
    point_geom = None
    polygon_geom = None
    properties = None

    for feature in geojson_obj["features"]:
        geom_type = feature["geometry"]["type"]
        # Use first feature's properties as representative since they are duplicated, 
        # or merge them if needed. Usually they are identical in this dataset.
        if properties is None:
            properties = feature["properties"]

        if geom_type == "Point":
            point_geom = shape(feature["geometry"])
        elif geom_type in ("Polygon", "MultiPolygon"):
            polygon_geom = shape(feature["geometry"])

    return properties, point_geom, polygon_geom

def map_properties(props):
    if not props:
        return {}
        
    # Helper to safe-get keys
    p = lambda k: props.get(k)
    
    return {
        "un_locode": p("UN/LOCODE"),
        "port_name": p("Port_Name"),

        "also_known_as": p("also_known_as"),
        "opened_in": p("opened_in"),
        "constructed_by": p("constructed_by"),
        "operated_by": p("operated_by"),
        "owned_by": p("owned_by"),
        "location": p("location"),
        "state": p("state"),
        "country": p("country"),

        "nav_area": p("NAV-AREA"),
        "publication": p("Publication"),
        "standard_nautical_chart": p("Standard Nautical Chart"),
        "digital_nautical_chart": p("Digital Nautical Chart"),
        "iho_s57_enc": p("IHO S-57 Electronic Navigational Chart"),
        "boundary_completed": p("Boundaries Completed"),
        "boundary_ref_id": p("Port - Boundary polygon Ref.ID"),

        "tidal_range": p("Tidal Range (m)"),
        "entrance_width": p("Entrance Width (m)"),
        "channel_depth": p("Channel Depth (m)"),
        "anchorage_depth": p("Anchorage Depth (m)"),
        "cargo_pier_depth": p("Cargo Pier Depth (m)"),
        "oil_terminal_depth": p("Oil Terminal Depth (m)"),
        "lng_terminal_depth": p("LNG Terminal Depth(m)"),
        "max_vessel_length": p("Max Vessel Length (m)"),
        "max_vessel_beam": p("Max Vessel Beam (m)"),
        "max_vessel_draft": p("Max Vessel Draft (m)"),
        "type_of_harbor": p("type_of_harbor"),
        "size_of_harbor": p("size_of_harbor"),
        "land_area": p("land_area"),
        "available_berths": p("available_berths"),
        "wharfs": p("wharfs"),

        "chairman": p("chairman"),
        "main_trades": p("main_trades"),
        "major_exports": p("major_exports"),
        "major_imports": p("major_imports"),

        "source_name": p("source_name"),
        "source_url": p("source_url"),
        "source_date": p("source_date"),
        "updates_source_urls": p("Updates / Source URLs"),
    }

def upsert_port(data, center_geom, boundary_geom, raw_geojson):
    conn = get_connection()
    cur = conn.cursor()

    sql = """
    INSERT INTO ports (
        un_locode, port_name, also_known_as, opened_in, constructed_by,
        operated_by, owned_by, location, state, country,
        nav_area, publication, standard_nautical_chart, digital_nautical_chart,
        iho_s57_enc, boundary_completed, boundary_ref_id,
        tidal_range, entrance_width, channel_depth, anchorage_depth,
        cargo_pier_depth, oil_terminal_depth, lng_terminal_depth,
        max_vessel_length, max_vessel_beam, max_vessel_draft,
        type_of_harbor, size_of_harbor, land_area,
        available_berths, wharfs,
        chairman, main_trades, major_exports, major_imports,
        source_name, source_url, source_date, updates_source_urls,
        center_geom, boundary_geom, geojson, updated_at
    )
    VALUES (
        %(un_locode)s, %(port_name)s, %(also_known_as)s, %(opened_in)s,
        %(constructed_by)s, %(operated_by)s, %(owned_by)s,
        %(location)s, %(state)s, %(country)s,
        %(nav_area)s, %(publication)s, %(standard_nautical_chart)s,
        %(digital_nautical_chart)s, %(iho_s57_enc)s,
        %(boundary_completed)s, %(boundary_ref_id)s,
        %(tidal_range)s, %(entrance_width)s, %(channel_depth)s,
        %(anchorage_depth)s, %(cargo_pier_depth)s,
        %(oil_terminal_depth)s, %(lng_terminal_depth)s,
        %(max_vessel_length)s, %(max_vessel_beam)s, %(max_vessel_draft)s,
        %(type_of_harbor)s, %(size_of_harbor)s, %(land_area)s,
        %(available_berths)s, %(wharfs)s,
        %(chairman)s, %(main_trades)s, %(major_exports)s, %(major_imports)s,
        %(source_name)s, %(source_url)s, %(source_date)s,
        %(updates_source_urls)s,
        ST_GeomFromText(%(center_wkt)s, 4326),
        ST_GeomFromText(%(boundary_wkt)s, 4326),
        %(geojson)s,
        now()
    )
    ON CONFLICT (un_locode)
    DO UPDATE SET
        geojson = EXCLUDED.geojson,
        center_geom = EXCLUDED.center_geom,
        boundary_geom = EXCLUDED.boundary_geom,
        updated_at = now();
    """

    payload = {
        **data,
        "center_wkt": center_geom.wkt if center_geom else None,
        "boundary_wkt": boundary_geom.wkt if boundary_geom else None,
        "geojson": Json(raw_geojson)
    }

    cur.execute(sql, payload)

    conn.commit()
    cur.close()
    conn.close()

def main():
    if not GEOJSON_DIR.exists():
        logger.error(f"Directory not found: {GEOJSON_DIR}")
        return

    create_ports_table()

    for file in GEOJSON_DIR.glob("*.geojson"):
        # Skip unrelated files if any
        if not file.is_file():
            continue
            
        try:
            with open(file) as f:
                geojson_obj = json.load(f)

            # 1. Sanitize NaN -> None
            geojson_obj = sanitize_for_json(geojson_obj)

            # 2. Parse
            props, center, boundary = parse_feature_collection(geojson_obj)
            mapped = map_properties(props)

            if not mapped.get("un_locode"):
                logger.warning(f"SKIPPING | {file.name} | No UN/LOCODE found")
                continue

            # 3. Upsert
            upsert_port(mapped, center, boundary, geojson_obj)

            logger.info(f"SUCCESS | {mapped['un_locode']} | {file.name}")

        except Exception as e:
            logger.error(f"FAILED | {file.name} | {e}")

if __name__ == "__main__":
    main()
