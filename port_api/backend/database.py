import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

# Force reload of environment variables - updated 2026-02-11
load_dotenv(override=True)

from urllib.parse import quote_plus

# Encode credentials to handle special characters (e.g. '@' in password)
db_user = quote_plus(os.getenv('DB_USER'))
db_pass = quote_plus(os.getenv('DB_PASS'))

DATABASE_URL = (
    f"postgresql+psycopg2://{db_user}:{db_pass}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    f"?sslmode={os.getenv('DB_SSLMODE')}"
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

# Dedicated PostgreSQL database for user accounts & credentials
users_db_name = os.getenv("USERS_DB_NAME", "users_db")
USERS_DATABASE_URL = (
    f"postgresql+psycopg2://{db_user}:{db_pass}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{users_db_name}"
    f"?sslmode={os.getenv('DB_SSLMODE')}"
)

users_engine = create_engine(USERS_DATABASE_URL, pool_pre_ping=True)
UsersSessionLocal = sessionmaker(bind=users_engine)
UsersBase = declarative_base()


