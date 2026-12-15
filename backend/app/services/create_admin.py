"""Secure one-time CLI bootstrap for creating the initial HR Administrator account."""
import getpass
import os
import sys

from app.core.database import Base, SessionLocal, engine
from app.core.security import get_password_hash
from app.models.user import Role, User


def create_initial_hr_admin() -> int:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        hr_role = db.query(Role).filter(Role.name == "hr_admin").first()
        if not hr_role:
            hr_role = Role(name="hr_admin", description="HR Administrator with full access")
            db.add(hr_role)
            db.commit()
            db.refresh(hr_role)

        email = (os.getenv("HR_ADMIN_EMAIL") or input("HR Admin Email: ")).strip().lower()
        if not email:
            print("Error: Email is required.")
            return 1

        existing_user = db.query(User).filter(User.email == email).first()
        if existing_user:
            print(f"Skipped: User '{email}' already exists.")
            return 0

        full_name = (os.getenv("HR_ADMIN_NAME") or input("HR Admin Full Name: ")).strip() or "HR Administrator"
        password = os.getenv("HR_ADMIN_PASSWORD") or getpass.getpass("HR Admin Password (min 8 chars): ")
        if len(password) < 8:
            print("Error: Password must be at least 8 characters.")
            return 1

        admin = User(
            email=email,
            full_name=full_name,
            hashed_password=get_password_hash(password),
            role_id=hr_role.id,
            is_active=True,
        )
        db.add(admin)
        db.commit()
        print(f"Success: HR Administrator '{email}' created.")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(create_initial_hr_admin())
