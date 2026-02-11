import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

DB_PARAMS = {
    "user": "postgres",
    "password": "Amansah@1717",
    "host": "localhost",
    "port": 5432
}

def create_database():
    try:
        # Connect to default 'postgres' database
        conn = psycopg2.connect(dbname="postgres", **DB_PARAMS)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cur = conn.cursor()
        
        # Check if database exists
        cur.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = 'port_geodata'")
        exists = cur.fetchone()
        
        if not exists:
            print("Database 'port_geodata' not found. Creating...")
            cur.execute("CREATE DATABASE port_geodata")
            print("Database 'port_geodata' created successfully.")
        else:
            print("Database 'port_geodata' already exists.")
            
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    create_database()
