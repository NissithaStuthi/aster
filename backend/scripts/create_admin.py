"""CLI helper to create or promote an ASTER administrator account."""

import argparse
from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.crud import user_repo
import app.models  # noqa: F401


def main() -> None:
    parser = argparse.ArgumentParser(description="Create or promote an ASTER admin user")
    parser.add_argument("--email", required=True, help="Admin email address")
    parser.add_argument("--password", required=True, help="Admin password (min 8 chars)")
    args = parser.parse_args()

    if len(args.password) < 8:
        raise SystemExit("Password must be at least 8 characters long.")

    Base.metadata.create_all(bind=engine)
    email = args.email.lower().strip()
    with SessionLocal() as db:
        existing = user_repo.get_by_email(db, email)
        if existing:
            user_repo.update(
                db,
                existing.id,
                password_hash=hash_password(args.password),
                role="admin",
                is_active=True,
            )
            print(f"Updated and promoted existing user '{email}' to administrator.")
        else:
            user_repo.create(
                db,
                email=email,
                password_hash=hash_password(args.password),
                role="admin",
                is_active=True,
            )
            print(f"Created new administrator account '{email}'.")


if __name__ == "__main__":
    main()
