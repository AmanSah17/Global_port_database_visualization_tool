import os
from dotenv import load_dotenv, find_dotenv
import psycopg2
from urllib.parse import quote_plus

# 1. Inspect initial environment
print("--- PRE-LOAD ENV ---")
print(f"DB_HOST: {os.environ.get('DB_HOST')}")
print(f"DB_NAME: {os.environ.get('DB_NAME')}")

# 2. Force load .env
dotenv_path = find_dotenv(usecwd=True)
print(f"Loading .env from: {dotenv_path}")
load_dotenv(dotenv_path, override=True)

print("--- POST-LOAD ENV ---")
print(f"DB_HOST: {os.environ.get('DB_HOST')}")
print(f"DB_NAME: {os.environ.get('DB_NAME')}")
print(f"DB_USER: {os.environ.get('DB_USER')}")
# Mask password
pass_len = len(os.environ.get('DB_PASS', ''))
print(f"DB_PASS: {'*' * pass_len}")

# 3. Construct URL manually to verify
db_user = quote_plus(os.environ.get('DB_USER', ''))
db_pass = quote_plus(os.environ.get('DB_PASS', ''))
db_host = os.environ.get('DB_HOST')
db_port = os.environ.get('DB_PORT')
db_name = os.environ.get('DB_NAME')

print(f"\nAttempting connection to {db_host}:{db_port}/{db_name} as {db_user}...")

try:
    conn = psycopg2.connect(
        dbname=db_name,
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASS'),
        host=db_host,
        port=db_port
    )
    print("SUCCESS: Connection established via psycopg2.")
    conn.close()
except Exception as e:
    print(f"FAILURE: Could not connect. Error: {e}")
