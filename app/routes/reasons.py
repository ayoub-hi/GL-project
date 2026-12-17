from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import current_user
from app.models import User
from app.schemas import ReasonOut
from app.services import reasons

router = APIRouter(prefix="/reasons", tags=["visit reasons"])


@router.get("", response_model=list[ReasonOut])
def list_reasons(_: User = Depends(current_user), db: Session = Depends(get_db)):
    return reasons.list_reasons(db)
