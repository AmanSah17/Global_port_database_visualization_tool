import psycopg2

DB_PARAMS = {
    "dbname": "port_geodata",
    "user": "postgres",
    "password": "Amansah@1717",
    "host": "localhost",
    "port": 5432
}

def verify_data():
    try:
        conn = psycopg2.connect(**DB_PARAMS)
        cur = conn.cursor()
        
        cur.execute("SELECT count(*) FROM ports;")
        count = cur.fetchone()[0]
        print(f"Total ports in database: {count}")
        
        cur.execute("SELECT un_locode, port_name FROM ports;")
        rows = cur.fetchall()
        print("Ports in DB:")
        for row in rows:
            print(f"- {row[0]}: {row[1]}")
            
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    verify_data()
