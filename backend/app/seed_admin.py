import os

from sqlalchemy import select

from app.core.security import hash_password
from app.main import app
from app.models.user import User


def main() -> None:
    email = os.environ["ADMIN_EMAIL"].strip().lower()
    password = os.environ["ADMIN_PASSWORD"]
    db = app.state.SessionLocal()
    if db.scalar(select(User).where(User.email == email)):
        print("Admin already exists")
        return
    db.add(User(email=email, password_hash=hash_password(password), role="admin"))
    db.commit()
    print(f"Admin {email} created")


if __name__ == "__main__":
    main()