import uuid
from datetime import datetime
from sqlalchemy import Column, Text, Boolean, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from database import UsersBase, users_engine, UsersSessionLocal


class User(UsersBase):
    """User account stored in the dedicated PostgreSQL users database."""
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(Text, nullable=False, unique=True, index=True)
    email = Column(Text, nullable=True, unique=True, index=True)
    full_name = Column(Text, nullable=True)
    hashed_password = Column(Text, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)


def init_users_db() -> None:
    """Create the users table if needed and ensure a default admin user exists."""
    from auth_service import get_password_hash

    UsersBase.metadata.create_all(bind=users_engine)
    db = UsersSessionLocal()
    try:
        existing = db.query(User).filter(User.username == "admin").first()
        if not existing:
            admin_user = User(
                username="admin",
                email="admin@deepdarshak.local",
                full_name="Administrator",
                hashed_password=get_password_hash("admin"),
                is_active=True,
            )
            db.add(admin_user)
            db.commit()
    finally:
        db.close()
