"""Small hand-written format-drift holdout (not seen by the engine authoring loop).

Includes identifier formats the regexes do not target, to measure honest
generalisation loss: day-month-year dates, unseparated phone numbers,
apartment addresses, chart numbers, ordinal dates.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from data.make_benchmark import Builder  # noqa: E402


def notes():
    out = []
    b = Builder()
    b.add("Clinic letter: ")
    b.phi("NAME", "Jasmine Okafor")
    b.add(" attended on ")
    b.phi("DATE", "12 May 2023")
    b.add(" and can be reached at ")
    b.phi("PHONE", "6175550123")
    b.add(". Chart #")
    b.phi("MRN", "A99881")
    b.add(". Address: 12B Cedar Lane Apt 4, ")
    b.phi("LOCATION", "Boston, MA")
    b.add(". Email ")
    b.phi("EMAIL", "jasmine.okafor@example.org")
    b.add(".")
    out.append({"id": "holdout-000", "text": "".join(b.parts), "entities": b.entities})

    b = Builder()
    b.add("Patient is ")
    b.phi("NAME", "alice morgan")
    b.add(", born ")
    b.phi("DATE", "May 12th, 2023")
    b.add(" and seen at ")
    b.phi("ORG", "Lakeside Regional Medical Center")
    b.add(". Next of kin: ")
    b.phi("NAME", "Robert Morgan")
    b.add(", phone ")
    b.phi("PHONE", "+1 617 555 0199")
    b.add(". No allergies.")
    out.append({"id": "holdout-001", "text": "".join(b.parts), "entities": b.entities})

    b = Builder()
    b.add("Reviewed by Dr. ")
    b.phi("NAME", "O'Neill")
    b.add(" at ")
    b.phi("ORG", "Mercy Medical Center")
    b.add(" on ")
    b.phi("DATE", "2024-02-30")
    b.add(". Student volunteer ")
    b.phi("NAME", "Daniel Foster")
    b.add(" lives at ")
    b.phi("ADDRESS", "88 Park Drive")
    b.add(", ")
    b.phi("LOCATION", "Portland, OR")
    b.add(" ")
    b.phi("ZIP", "97205")
    b.add(". Email ")
    b.phi("EMAIL", "daniel.foster@example.org")
    b.add(" and call ")
    b.phi("PHONE", "503-555-0144")
    b.add(".")
    out.append({"id": "holdout-002", "text": "".join(b.parts), "entities": b.entities})

    b = Builder()
    b.add("Follow-up for ")
    b.phi("NAME", "Maria Alvarez")
    b.add(", ")
    b.phi("AGE", "67-year-old")
    b.add(", at ")
    b.phi("ADDRESS", "5 Oak Rd")
    b.add(", ")
    b.phi("LOCATION", "Springfield, IL")
    b.add(". Phone: ")
    b.phi("PHONE", "217-555-0100")
    b.add("; SSN ")
    b.phi("SSN", "123-45-6789")
    b.add("; portal ")
    b.phi("URL", "https://my.example.org/patient/55")
    b.add("; IP ")
    b.phi("IP", "192.168.1.10")
    b.add(". Recheck HbA1c in 3 months.")
    out.append({"id": "holdout-003", "text": "".join(b.parts), "entities": b.entities})

    b = Builder()
    b.add("Discharge note: ")
    b.add("Mr. ")
    b.phi("NAME", "Kenji Chen")
    b.add(", ")
    b.phi("AGE", "age 58")
    b.add(", admitted ")
    b.phi("DATE", "03/04/2025")
    b.add(" under Dr. ")
    b.phi("NAME", "Elena Silva")
    b.add(" at ")
    b.phi("ORG", "Stanford Health Center")
    b.add(".")
    out.append({"id": "holdout-004", "text": "".join(b.parts), "entities": b.entities})
    return out


if __name__ == "__main__":
    path = Path(__file__).resolve().parent / "holdout.jsonl"
    with path.open("w") as f:
        for note in notes():
            f.write(json.dumps(note) + "\n")
    print(f"wrote {path}")
