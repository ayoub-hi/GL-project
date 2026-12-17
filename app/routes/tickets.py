from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import current_user, require_roles, staff
from app.models import Role, User
from app.schemas import StatusIn, TicketOut
from app.services import tickets
from app.types import DbId

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.get("/mine", response_model=list[TicketOut])
def mine(
    user: User = Depends(require_roles(Role.PATIENT)), db: Session = Depends(get_db)
):
    return tickets.my_tickets(db, user)


@router.get("/{ticket_id}", response_model=TicketOut)
def read(
    ticket_id: DbId,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    return tickets.get_ticket(db, user, ticket_id)


@router.patch("/{ticket_id}/status", response_model=TicketOut)
def change_status(
    ticket_id: DbId,
    data: StatusIn,
    user: User = Depends(staff),
    db: Session = Depends(get_db),
):
    return tickets.ticket_view(
        db, tickets.change_status(db, user, ticket_id, data.status)
    )
