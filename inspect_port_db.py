import psycopg2
from psycopg2.extras import RealDictCursor
import json
from datetime import datetime

DB_CONN_PARAMS = {
    "dbname": "port_geodata",
    "user": "postgres",
    "password": "deepd@321",
    "host": "localhost",
    "port": 5432
}

def default_converter(o):
    if isinstance(o, datetime):
        return o.isoformat()
    return str(o)

def inspect_db():
    try:
        conn = psycopg2.connect(**DB_CONN_PARAMS)
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        print("--- Table Columns & Types ---")
        cur.execute("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name = 'ports';
        """)
        columns = cur.fetchall()
        for col in columns:
            print(f"{col['column_name']}: {col['data_type']}")
            
        print("\n--- Sample Data (First Row) ---")
        cur.execute("SELECT * FROM ports LIMIT 1;")
        row = cur.fetchone()
        
        if row:
            # Print keys and values, truncating long values
            for key, value in row.items():
                val_str = str(value)
                if len(val_str) > 100:
                    val_str = val_str[:100] + "..."
                print(f"{key}: {val_str}")
        else:
            print("Table 'ports' is empty.")
            
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    inspect_db()
