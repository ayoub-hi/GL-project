"""Pure business rules: no database, no HTTP. Easy to unit test."""

from collections.abc import Iterable
from datetime import datetime, timedelta

from app.models import TicketStatus

S = TicketStatus

ALLOWED_TRANSITIONS: dict[TicketStatus, set[TicketStatus]] = {
    S.EN_ATTENTE: {S.APPELE},
    S.APPELE: {S.EN_CONSULTATION, S.ABSENT},
    S.EN_CONSULTATION: {S.TERMINE},
    S.TERMINE: set(),
    S.ABSENT: set(),
}


class IllegalTransition(Exception):
    pass


def check_transition(current: TicketStatus, new: TicketStatus) -> None:
    if new not in ALLOWED_TRANSITIONS[current]:
        raise IllegalTransition(f"Transition {current} -> {new} is not allowed")


def waiting_queue(tickets: Iterable) -> list:
    """Waiting tickets in call order: priority first, then by number."""
    waiting = [t for t in tickets if t.status == S.EN_ATTENTE]
    return sorted(waiting, key=lambda t: (not t.reason.is_priority, t.number))


def estimate_times(
    tickets: Iterable, day_start: datetime, now: datetime
) -> dict[int, datetime]:
    """Cascading estimate: ticket id -> expected start of its consultation."""
    tickets = list(tickets)
    cursor = max(now, day_start)

    for ticket in tickets:
        duration = timedelta(minutes=ticket.reason.duration_minutes)
        if ticket.status == S.EN_CONSULTATION:
            # If the consultation overruns, the next patient is expected now.
            cursor = max(cursor, ticket.consultation_started_at + duration)
        elif ticket.status == S.APPELE:
            cursor += duration

    estimates = {}
    for ticket in waiting_queue(tickets):
        estimates[ticket.id] = cursor
        cursor += timedelta(minutes=ticket.reason.duration_minutes)
    return estimates
