import psycopg2
import os
from dotenv import load_dotenv

load_dotenv(override=True)

conn = psycopg2.connect(
    dbname=os.getenv('DB_NAME'),
    user=os.getenv('DB_USER'),
    password=os.getenv('DB_PASS'),
    host=os.getenv('DB_HOST'),
    port=os.getenv('DB_PORT')
)
cur = conn.cursor()

for table in ['straits', 'maritime_zones', 'coastlines']:
    print(f"\n=== Columns for {table} ===")
    cur.execute(f"SELECT column_name, data_type, column_default FROM information_schema.columns WHERE table_name = '{table}'")
    for row in cur.fetchall():
        print(row)

cur.close()
conn.close()
