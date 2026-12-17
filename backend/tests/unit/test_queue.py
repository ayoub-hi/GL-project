from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

from app.models import TicketStatus as S
from app.services.queue import IllegalTransition, check_transition, estimate_times

NINE = datetime(2026, 1, 10, 9, 0, tzinfo=UTC)


def ticket(number, minutes, status=S.EN_ATTENTE, priority=False, started=None):
    return SimpleNamespace(
        id=number,
        number=number,
        status=status,
        consultation_started_at=started,
        reason=SimpleNamespace(duration_minutes=minutes, is_priority=priority),
    )


def at(minutes):
    return NINE + timedelta(minutes=minutes)


def test_estimates_cascade_from_the_start_of_the_day():
    tickets = [ticket(1, 10), ticket(2, 20), ticket(3, 10)]
    result = estimate_times(tickets, day_start=NINE, now=at(-60))
    assert result == {1: at(0), 2: at(10), 3: at(30)}


def test_absent_patient_moves_the_next_ones_earlier():
    tickets = [ticket(1, 10, S.ABSENT), ticket(2, 20), ticket(3, 10)]
    result = estimate_times(tickets, day_start=NINE, now=NINE)
    assert result == {2: at(0), 3: at(20)}


def test_emergency_goes_to_the_head_of_the_queue():
    tickets = [ticket(1, 10), ticket(2, 20), ticket(3, 15, priority=True)]
    result = estimate_times(tickets, day_start=NINE, now=NINE)
    assert result == {3: at(0), 1: at(15), 2: at(25)}


def test_late_consultation_delays_the_queue():
    current = ticket(1, 10, S.EN_CONSULTATION, started=NINE)
    result = estimate_times([current, ticket(2, 20)], day_start=NINE, now=at(25))
    assert result == {2: at(25)}


def test_called_patient_still_takes_their_slot():
    tickets = [ticket(1, 20, S.APPELE), ticket(2, 10)]
    assert estimate_times(tickets, day_start=NINE, now=at(5)) == {2: at(25)}


@pytest.mark.parametrize(
    "current,new",
    [
        (S.EN_ATTENTE, S.APPELE),
        (S.APPELE, S.EN_CONSULTATION),
        (S.APPELE, S.ABSENT),
        (S.EN_CONSULTATION, S.TERMINE),
    ],
)
def test_legal_transitions(current, new):
    check_transition(current, new)


@pytest.mark.parametrize(
    "current,new",
    [
        (S.EN_ATTENTE, S.TERMINE),
        (S.EN_ATTENTE, S.ABSENT),
        (S.TERMINE, S.EN_ATTENTE),
        (S.ABSENT, S.APPELE),
    ],
)
def test_illegal_transitions(current, new):
    with pytest.raises(IllegalTransition):
        check_transition(current, new)
