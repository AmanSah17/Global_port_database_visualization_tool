import psycopg2
import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path('port_api/.env'), override=True)

conn = psycopg2.connect(
    dbname=os.getenv('DB_NAME'),
    user=os.getenv('DB_USER'),
    password=os.getenv('DB_PASS'),
    host=os.getenv('DB_HOST'),
    port=os.getenv('DB_PORT')
)
cur = conn.cursor()

print("Truncating tables...")
cur.execute("TRUNCATE TABLE coastlines, straits, maritime_zones RESTART IDENTITY CASCADE")
conn.commit()
print("Done.")

cur.close()
conn.close()
