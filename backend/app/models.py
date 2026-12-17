import datetime as dt
from datetime import datetime, time
from enum import StrEnum

from sqlalchemy import Enum, ForeignKey, Index, String, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base, UTCDateTime, utcnow


class Role(StrEnum):
    PATIENT = "PATIENT"
    SECRETARY = "SECRETARY"
    DOCTOR = "DOCTOR"


class TicketStatus(StrEnum):
    EN_ATTENTE = "EN_ATTENTE"
    APPELE = "APPELE"
    EN_CONSULTATION = "EN_CONSULTATION"
    TERMINE = "TERMINE"
    ABSENT = "ABSENT"


ACTIVE_STATUSES = (
    TicketStatus.EN_ATTENTE,
    TicketStatus.APPELE,
    TicketStatus.EN_CONSULTATION,
)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str] = mapped_column(String(100))
    role: Mapped[Role] = mapped_column(Enum(Role, native_enum=False, length=20))


class Specialty(Base):
    __tablename__ = "specialties"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)


class VisitReason(Base):
    __tablename__ = "visit_reasons"
    __table_args__ = (UniqueConstraint("specialty_id", "label"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    specialty_id: Mapped[int] = mapped_column(ForeignKey("specialties.id"), index=True)
    label: Mapped[str] = mapped_column(String(100))
    duration_minutes: Mapped[int]
    is_priority: Mapped[bool] = mapped_column(default=False)

    specialty: Mapped[Specialty] = relationship()


class ConsultationDay(Base):
    __tablename__ = "consultation_days"
    __table_args__ = (UniqueConstraint("doctor_id", "date"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    date: Mapped[dt.date] = mapped_column(index=True)
    start_time: Mapped[time]
    is_open: Mapped[bool] = mapped_column(default=True)

    doctor: Mapped[User] = relationship()


_BUSY = text("status IN ('APPELE', 'EN_CONSULTATION')")
_ACTIVE = text("status IN ('EN_ATTENTE', 'APPELE', 'EN_CONSULTATION')")


class Ticket(Base):
    __tablename__ = "tickets"
    __table_args__ = (
        UniqueConstraint("day_id", "number"),
        Index("ix_tickets_day_status", "day_id", "status"),
        # The database itself guarantees these two business rules.
        Index(
            "uq_one_patient_in_progress_per_day",
            "day_id",
            unique=True,
            postgresql_where=_BUSY,
            sqlite_where=_BUSY,
        ),
        Index(
            "uq_one_active_ticket_per_patient",
            "day_id",
            "patient_id",
            unique=True,
            postgresql_where=_ACTIVE,
            sqlite_where=_ACTIVE,
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    day_id: Mapped[int] = mapped_column(ForeignKey("consultation_days.id"), index=True)
    # Empty for walk-in patients registered by the secretary.
    patient_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), index=True)
    patient_name: Mapped[str] = mapped_column(String(100))
    reason_id: Mapped[int] = mapped_column(ForeignKey("visit_reasons.id"), index=True)
    number: Mapped[int]
    status: Mapped[TicketStatus] = mapped_column(
        Enum(TicketStatus, native_enum=False, length=20),
        default=TicketStatus.EN_ATTENTE,
    )
    estimated_time: Mapped[datetime | None] = mapped_column(UTCDateTime)
    consultation_started_at: Mapped[datetime | None] = mapped_column(UTCDateTime)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=utcnow)

    day: Mapped[ConsultationDay] = relationship()
    reason: Mapped[VisitReason] = relationship()
