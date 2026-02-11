import psycopg2
from psycopg2.extras import RealDictCursor
import os

DB_CONN_PARAMS = {
    "dbname": "port_geodata",
    "user": "postgres",
    "password": "Amansah@1717",
    "host": "localhost",
    "port": 5432
}

def inspect_db():
    try:
        conn = psycopg2.connect(**DB_CONN_PARAMS)
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        # Check if table exists
        cur.execute("SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'ports');")
        exists = cur.fetchone()['exists']
        
        if not exists:
            print("Table 'ports' does NOT exist.")
            return

        print("Table 'ports' exists.")
        
        # Count rows
        cur.execute("SELECT COUNT(*) FROM ports;")
        count = cur.fetchone()['count']
        print(f"Total rows in 'ports': {count}")
        
        # Show first 5 rows (key columns)
        cur.execute("SELECT port_id, un_locode, port_name, country FROM ports LIMIT 5;")
        rows = cur.fetchall()
        print("\nFirst 5 rows:")
        for row in rows:
            print(row)
            
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"Error inspecting DB: {e}")

if __name__ == "__main__":
    inspect_db()
