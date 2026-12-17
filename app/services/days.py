from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.config import settings
from app.models import ConsultationDay, Role, User
from app.services.errors import Conflict, Forbidden, Invalid, NotFound


def local_today() -> date:
    return datetime.now(ZoneInfo(settings.timezone)).date()


def day_start(day: ConsultationDay) -> datetime:
    return datetime.combine(day.date, day.start_time, ZoneInfo(settings.timezone))


def check_manages(day: ConsultationDay, user: User) -> None:
    """A doctor only manages their own days; the secretary manages all of them."""
    if user.role == Role.DOCTOR and day.doctor_id != user.id:
        raise Forbidden("This consultation day belongs to another doctor")


def get_day(db: Session, day_id: int, *, lock: bool = False) -> ConsultationDay:
    query = select(ConsultationDay).where(ConsultationDay.id == day_id)
    if lock:
        # Serialises concurrent changes to the same queue (PostgreSQL row lock).
        query = query.with_for_update()
    day = db.scalar(query)
    if day is None:
        raise NotFound("Consultation day not found")
    return day


def list_days(db: Session, user: User) -> list[ConsultationDay]:
    query = (
        select(ConsultationDay)
        .options(joinedload(ConsultationDay.doctor))
        .where(ConsultationDay.date >= local_today())
        .order_by(ConsultationDay.date, ConsultationDay.id)
    )
    if user.role == Role.DOCTOR:
        query = query.where(ConsultationDay.doctor_id == user.id)
    return list(db.scalars(query))


def create_day(
    db: Session, user: User, doctor_id: int, on, start_time
) -> ConsultationDay:
    if user.role == Role.DOCTOR and doctor_id != user.id:
        raise Forbidden("A doctor can only create their own consultation days")
    doctor = db.get(User, doctor_id)
    if doctor is None or doctor.role != Role.DOCTOR:
        raise NotFound("Doctor not found")
    if on < local_today():
        raise Invalid("The date cannot be in the past")
    day = ConsultationDay(doctor=doctor, date=on, start_time=start_time)
    db.add(day)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise Conflict(
            "This doctor already has a consultation day on that date"
        ) from None
    return day


def set_open(db: Session, user: User, day_id: int, is_open: bool) -> ConsultationDay:
    day = get_day(db, day_id, lock=True)
    check_manages(day, user)
    day.is_open = is_open
    db.commit()
    return day
