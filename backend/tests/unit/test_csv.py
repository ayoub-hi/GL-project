from app.services.reasons import parse_csv


def test_csv_is_cleaned_and_bad_lines_are_reported():
    lines = [
        "specialty,reason,duration_minutes,priority",
        "  general   MEDICINE , check-up ,10, FALSE",
        "General medicine,Check-up,10,false",
        "General medicine,Consultation,abc,false",
        ",Emergency,15,true",
    ]
    rows, errors = parse_csv(lines)
    assert rows == [
        {
            "specialty": "General medicine",
            "label": "Check-up",
            "duration_minutes": 10,
            "is_priority": False,
        }
    ]
    assert len(errors) == 3
