import csv
from collections.abc import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import Specialty, VisitReason


def list_reasons(db: Session) -> list[VisitReason]:
    query = select(VisitReason).options(joinedload(VisitReason.specialty))
    return list(db.scalars(query.order_by(VisitReason.id)))


def parse_csv(lines: Iterable[str]) -> tuple[list[dict], list[str]]:
    """Clean the specialty CSV. Returns (valid rows, reasons for rejected lines)."""
    rows, errors, seen = [], [], set()
    for number, raw in enumerate(csv.DictReader(lines), start=2):
        specialty = " ".join((raw.get("specialty") or "").split()).capitalize()
        label = " ".join((raw.get("reason") or "").split()).capitalize()
        duration = (raw.get("duration_minutes") or "").strip()
        priority = (raw.get("priority") or "").strip().lower()
        if not specialty or not label:
            errors.append(f"line {number}: missing specialty or reason")
        elif not duration.isdecimal() or not 1 <= int(duration) <= 240:
            errors.append(f"line {number}: duration must be between 1 and 240")
        elif priority not in ("true", "false"):
            errors.append(f"line {number}: priority must be true or false")
        elif (specialty, label) in seen:
            errors.append(f"line {number}: duplicate")
        else:
            seen.add((specialty, label))
            rows.append(
                {
                    "specialty": specialty,
                    "label": label,
                    "duration_minutes": int(duration),
                    "is_priority": priority == "true",
                }
            )
    return rows, errors


def import_reasons(db: Session, rows: list[dict]) -> None:
    """Insert or update; safe to run several times."""
    for row in rows:
        name = row["specialty"]
        specialty = db.scalar(select(Specialty).where(Specialty.name == name))
        if specialty is None:
            specialty = Specialty(name=name)
            db.add(specialty)
            db.flush()
        reason = db.scalar(
            select(VisitReason).where(
                VisitReason.specialty_id == specialty.id,
                VisitReason.label == row["label"],
            )
        )
        if reason is None:
            reason = VisitReason(specialty_id=specialty.id, label=row["label"])
            db.add(reason)
        reason.duration_minutes = row["duration_minutes"]
        reason.is_priority = row["is_priority"]
    db.commit()
