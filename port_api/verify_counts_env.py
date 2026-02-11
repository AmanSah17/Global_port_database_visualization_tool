import psycopg2
import os
from dotenv import load_dotenv

load_dotenv(override=True)

try:
    conn = psycopg2.connect(
        dbname=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASS'),
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT')
    )
    cur = conn.cursor()
    
    print(f"Connecting to: {os.getenv('DB_NAME')}")
    
    cur.execute("SELECT count(*) FROM ports")
    print(f"Ports: {cur.fetchone()[0]}")
    
    cur.execute("SELECT count(*) FROM straits")
    print(f"Straits: {cur.fetchone()[0]}")
    
    cur.execute("SELECT count(*) FROM maritime_zones")
    print(f"Maritime Zones: {cur.fetchone()[0]}")
    
    cur.close()
    conn.close()
except Exception as e:
    print(f"Error: {e}")
