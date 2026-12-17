from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Role, User
from app.security import hash_password, verify_password
from app.services.errors import Conflict


def register(db: Session, name: str, email: str, password: str) -> User:
    user = User(
        name=name,
        email=email.lower(),
        password_hash=hash_password(password),
        role=Role.PATIENT,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise Conflict("This email is already registered") from None
    return user


def authenticate(db: Session, email: str, password: str) -> User | None:
    user = db.scalar(select(User).where(User.email == email.lower()))
    if user and verify_password(password, user.password_hash):
        return user
    return None


def list_doctors(db: Session) -> list[User]:
    return list(
        db.scalars(select(User).where(User.role == Role.DOCTOR).order_by(User.name))
    )
