from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import utcnow
from app.models import (
    ACTIVE_STATUSES,
    Role,
    Ticket,
    TicketStatus,
    User,
    VisitReason,
)
from app.services import days, queue
from app.services.errors import Conflict, Forbidden, Invalid, NotFound


def _tickets_by_day(db: Session, day_ids: set[int]) -> dict[int, list[Ticket]]:
    query = (
        select(Ticket)
        .options(joinedload(Ticket.reason))  # avoids one query per ticket (N+1)
        .where(Ticket.day_id.in_(day_ids))
        .order_by(Ticket.number)
    )
    grouped = {day_id: [] for day_id in day_ids}
    for ticket in db.scalars(query):
        grouped[ticket.day_id].append(ticket)
    return grouped


def _day_tickets(db: Session, day_id: int) -> list[Ticket]:
    return _tickets_by_day(db, {day_id})[day_id]


def recalculate(db: Session, day) -> None:
    """Store fresh estimated times for every ticket of the day."""
    db.flush()
    tickets = _day_tickets(db, day.id)
    estimates = queue.estimate_times(tickets, days.day_start(day), utcnow())
    for ticket in tickets:
        ticket.estimated_time = estimates.get(ticket.id)


def day_queue(db: Session, day) -> list[dict]:
    """Current view of a day. Estimates are computed live so delays show up."""
    return _views(day, _day_tickets(db, day.id))


def _views(day, tickets: list[Ticket]) -> list[dict]:
    estimates, positions = {}, {}
    if day.date >= days.local_today():
        estimates = queue.estimate_times(tickets, days.day_start(day), utcnow())
        positions = {t.id: i for i, t in enumerate(queue.waiting_queue(tickets), 1)}
    return [_view(t, estimates.get(t.id), positions.get(t.id)) for t in tickets]


def _view(ticket: Ticket, estimated_time, position) -> dict:
    return {
        "id": ticket.id,
        "day_id": ticket.day_id,
        "number": ticket.number,
        "patient_name": ticket.patient_name,
        "reason": ticket.reason.label,
        "is_priority": ticket.reason.is_priority,
        "status": ticket.status,
        "estimated_time": estimated_time,
        "position": position,
    }


def ticket_view(db: Session, ticket: Ticket) -> dict:
    return next(v for v in day_queue(db, ticket.day) if v["id"] == ticket.id)


def _commit(db: Session, message: str) -> None:
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise Conflict(message) from None


def create_ticket(
    db: Session, user: User, day_id: int, reason_id: int, patient_name: str | None
) -> Ticket:
    day = days.get_day(db, day_id, lock=True)
    reason = db.get(VisitReason, reason_id)
    if reason is None:
        raise NotFound("Visit reason not found")
    if not day.is_open or day.date < days.local_today():
        raise Conflict("This consultation day is closed")

    if user.role == Role.PATIENT:
        if reason.is_priority:
            raise Forbidden("Only the practice can declare an emergency")
        patient_id, name = user.id, user.name
        already = db.scalar(
            select(Ticket.id).where(
                Ticket.day_id == day.id,
                Ticket.patient_id == user.id,
                Ticket.status.in_(ACTIVE_STATUSES),
            )
        )
        if already:
            raise Conflict("You already have an active ticket for this day")
    else:
        days.check_manages(day, user)
        patient_id, name = None, (patient_name or "").strip()
        if not name:
            raise Invalid("The patient name is required")

    last = db.scalar(select(func.max(Ticket.number)).where(Ticket.day_id == day.id))
    ticket = Ticket(
        day=day,
        patient_id=patient_id,
        patient_name=name,
        reason=reason,
        number=(last or 0) + 1,
    )
    db.add(ticket)
    try:
        recalculate(db, day)
    except IntegrityError:
        db.rollback()
        raise Conflict("The queue changed, please try again") from None
    _commit(db, "The queue changed, please try again")
    return ticket


def call_next(db: Session, user: User, day_id: int) -> Ticket:
    day = days.get_day(db, day_id, lock=True)
    days.check_manages(day, user)
    if day.date != days.local_today():
        raise Conflict("Patients can only be called on the day of the consultation")
    tickets = _day_tickets(db, day.id)
    busy = (TicketStatus.APPELE, TicketStatus.EN_CONSULTATION)
    if any(t.status in busy for t in tickets):
        raise Conflict("A patient is already called or in consultation")
    waiting = queue.waiting_queue(tickets)
    if not waiting:
        raise NotFound("No patient is waiting")
    ticket = waiting[0]
    queue.check_transition(ticket.status, TicketStatus.APPELE)
    ticket.status = TicketStatus.APPELE
    recalculate(db, day)
    _commit(db, "Another patient was just called")
    return ticket


def change_status(db: Session, user: User, ticket_id: int, new: TicketStatus) -> Ticket:
    ticket = db.get(Ticket, ticket_id)
    if ticket is None:
        raise NotFound("Ticket not found")
    day = days.get_day(db, ticket.day_id, lock=True)
    days.check_manages(day, user)
    db.refresh(ticket)  # it may have changed while we waited for the lock
    if new == TicketStatus.APPELE:
        raise Conflict("Use 'call next' so that the queue order is respected")
    queue.check_transition(ticket.status, new)
    ticket.status = new
    if new == TicketStatus.EN_CONSULTATION:
        ticket.consultation_started_at = utcnow()
    recalculate(db, day)
    _commit(db, "The queue changed, please try again")
    return ticket


def my_tickets(db: Session, user: User) -> list[dict]:
    query = (
        select(Ticket)
        .options(joinedload(Ticket.day))
        .where(Ticket.patient_id == user.id)
        .order_by(Ticket.created_at.desc())
        .limit(10)
    )
    mine = list(db.scalars(query))
    # Load all the queues at once: one query, not one per ticket (N+1).
    queues = _tickets_by_day(db, {t.day_id for t in mine})
    views = {}
    for day in {t.day for t in mine}:
        for view in _views(day, queues[day.id]):
            views[view["id"]] = view | {"date": day.date}
    return [views[t.id] for t in mine]


def get_ticket(db: Session, user: User, ticket_id: int) -> dict:
    ticket = db.get(Ticket, ticket_id)
    # Same answer for "missing" and "not yours", so ids cannot be probed.
    if ticket is None or (user.role == Role.PATIENT and ticket.patient_id != user.id):
        raise NotFound("Ticket not found")
    if user.role == Role.DOCTOR:
        days.check_manages(ticket.day, user)
    return ticket_view(db, ticket)
