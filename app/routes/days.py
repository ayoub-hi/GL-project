from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import current_user, staff
from app.models import User
from app.schemas import DayIn, DayOut, DayPatch, TicketIn, TicketOut
from app.services import days, tickets
from app.types import DbId

router = APIRouter(prefix="/days", tags=["consultation days"])


@router.get("", response_model=list[DayOut])
def list_days(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return days.list_days(db, user)


@router.post("", response_model=DayOut, status_code=201)
def create_day(data: DayIn, user: User = Depends(staff), db: Session = Depends(get_db)):
    return days.create_day(db, user, data.doctor_id, data.date, data.start_time)


@router.patch("/{day_id}", response_model=DayOut)
def update_day(
    day_id: DbId,
    data: DayPatch,
    user: User = Depends(staff),
    db: Session = Depends(get_db),
):
    return days.set_open(db, user, day_id, data.is_open)


@router.get("/{day_id}/tickets", response_model=list[TicketOut])
def day_tickets(day_id: DbId, user: User = Depends(staff), db: Session = Depends(get_db)):
    day = days.get_day(db, day_id)
    days.check_manages(day, user)
    return tickets.day_queue(db, day)


@router.post("/{day_id}/tickets", response_model=TicketOut, status_code=201)
def take_ticket(
    day_id: DbId,
    data: TicketIn,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    ticket = tickets.create_ticket(db, user, day_id, data.reason_id, data.patient_name)
    return tickets.ticket_view(db, ticket)


@router.post("/{day_id}/call-next", response_model=TicketOut)
def call_next(day_id: DbId, user: User = Depends(staff), db: Session = Depends(get_db)):
    return tickets.ticket_view(db, tickets.call_next(db, user, day_id))
