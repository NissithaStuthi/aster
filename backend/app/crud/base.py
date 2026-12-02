from typing import Any, Generic, TypeVar
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import Base

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    """Generic SQLAlchemy CRUD repository shared across ASTER domain models."""

    def __init__(self, model: type[ModelT]) -> None:
        self.model = model

    def create(self, db: Session, **fields: Any) -> ModelT:
        """Create and persist a new model instance."""
        instance = self.model(**fields)
        db.add(instance)
        db.commit()
        db.refresh(instance)
        return instance

    def get(self, db: Session, record_id: int) -> ModelT | None:
        """Fetch a single record by primary key."""
        return db.get(self.model, record_id)

    def list(self, db: Session, *, offset: int = 0, limit: int = 100) -> list[ModelT]:
        """List records with pagination."""
        stmt = select(self.model).offset(offset).limit(limit)
        return list(db.scalars(stmt).all())

    def update(self, db: Session, record_id: int, **updates: Any) -> ModelT | None:
        """Update an existing record by primary key."""
        instance = self.get(db, record_id)
        if instance is None:
            return None
        for key, value in updates.items():
            if hasattr(instance, key):
                setattr(instance, key, value)
        db.commit()
        db.refresh(instance)
        return instance

    def delete(self, db: Session, record_id: int) -> bool:
        """Delete a record by primary key. Returns True if deleted."""
        instance = self.get(db, record_id)
        if instance is None:
            return False
        db.delete(instance)
        db.commit()
        return True
