from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import current_user, staff
from app.models import User
from app.schemas import LoginIn, RegisterIn, TokenOut, UserOut
from app.security import create_token
from app.services import auth

router = APIRouter(prefix="/auth", tags=["auth"])


def _token(user: User) -> dict:
    return {"access_token": create_token(user.id), "user": user}


@router.post("/register", response_model=TokenOut, status_code=201)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    """Public registration always creates a PATIENT account."""
    return _token(auth.register(db, data.name, data.email, data.password))


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = auth.authenticate(db, data.email, data.password)
    if user is None:
        raise HTTPException(401, "Wrong email or password")
    return _token(user)


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return user


@router.get("/doctors", response_model=list[UserOut])
def doctors(_: User = Depends(staff), db: Session = Depends(get_db)):
    return auth.list_doctors(db)
