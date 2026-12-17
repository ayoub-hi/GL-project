"""Fill the database with demo data. Safe to run several times.

Run after the migrations: python seed.py
"""

from datetime import time, timedelta
from pathlib import Path

from sqlalchemy import select

from app.database import SessionLocal
from app.models import ConsultationDay, Role, Ticket, User, VisitReason
from app.security import hash_password
from app.services import days, reasons, tickets

# Public demo credentials, listed in the README. Never use them for real data.
DEMO_PASSWORD = "Demo1234!"
USERS = [
    ("Dr. Amine Benali", "doctor@demo.dz", Role.DOCTOR),
    ("Sara Haddad", "secretary@demo.dz", Role.SECRETARY),
    ("Yacine Meziane", "patient@demo.dz", Role.PATIENT),
]
CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "motifs.csv"


def main() -> None:
    with SessionLocal() as db:
        with CSV_PATH.open(encoding="utf-8-sig", newline="") as file:
            rows, errors = reasons.parse_csv(file)
        reasons.import_reasons(db, rows)
        for error in errors:
            print("CSV rejected", error)

        users = {}
        for name, email, role in USERS:
            user = db.scalar(select(User).where(User.email == email))
            if user is None:
                user = User(
                    name=name,
                    email=email,
                    role=role,
                    password_hash=hash_password(DEMO_PASSWORD),
                )
                db.add(user)
                db.commit()
            users[role] = user

        doctor = users[Role.DOCTOR]
        for offset in (0, 1):
            on = days.local_today() + timedelta(days=offset)
            exists = db.scalar(
                select(ConsultationDay.id).where(
                    ConsultationDay.doctor_id == doctor.id, ConsultationDay.date == on
                )
            )
            if not exists:
                days.create_day(db, doctor, doctor.id, on, time(9, 0))

        today = db.scalar(
            select(ConsultationDay).where(
                ConsultationDay.doctor_id == doctor.id,
                ConsultationDay.date == days.local_today(),
            )
        )
        if not db.scalar(select(Ticket.id).where(Ticket.day_id == today.id)):
            normal = db.scalars(
                select(VisitReason).where(VisitReason.is_priority.is_(False))
            ).all()
            secretary = users[Role.SECRETARY]
            for i, name in enumerate(["Lina K.", "Omar B.", "Nadia S."]):
                reason = normal[i % len(normal)]
                tickets.create_ticket(db, secretary, today.id, reason.id, name)
        print("Seed done. Demo password:", DEMO_PASSWORD)


if __name__ == "__main__":
    main()
