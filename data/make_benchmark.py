"""Generate a deterministic synthetic clinical-note PHI benchmark.

This is a stress test for the rule engine, not real patient data. Replace or
supplement it with an i2b2/n2c2 corpus obtained under a data-use agreement.
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from deid.lexicon import CITIES, FIRST_NAMES, HOSPITALS, LAST_NAMES  # noqa: E402

STATES = ["MA", "IL", "OH", "TX", "PA", "NY", "CA", "WA", "FL", "GA"]
STREETS = ["Maple", "Oak", "Cedar", "Pine", "Washington", "Lake", "Hill", "Park"]
STREET_TYPES = ["St", "Ave", "Rd", "Blvd", "Lane", "Drive", "Court", "Way"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


class Builder:
    def __init__(self):
        self.parts = []
        self.entities = []
        self.pos = 0

    def add(self, text):
        self.parts.append(text)
        self.pos += len(text)

    def phi(self, label, text):
        start = self.pos
        self.add(text)
        self.entities.append({"start": start, "end": self.pos, "label": label, "text": text})

    def build(self):
        return "".join(self.parts), self.entities


def make_notes(seed=42, count=80):
    rng = random.Random(seed)
    notes = []
    for i in range(count):
        b = Builder()
        first, last = rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)
        doctor_first, doctor_last = rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)
        city, state = rng.choice(CITIES), rng.choice(STATES)
        hospital = rng.choice(HOSPITALS)
        month = rng.choice(MONTHS)
        day = rng.randint(1, 28)
        year = rng.randint(2020, 2026)
        fmt = rng.choice(["long", "slash", "iso"])
        if fmt == "long":
            date = f"{month} {day}, {year}"
        elif fmt == "slash":
            date = f"{rng.randint(1, 12):02d}/{rng.randint(1, 28):02d}/{year}"
        else:
            date = f"{year}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}"
        phone = rng.choice([f"({rng.randint(200,989)}) {rng.randint(200,989)}-{rng.randint(1000,9999)}",
                            f"{rng.randint(200,989)}-{rng.randint(200,989)}-{rng.randint(1000,9999)}"])
        mrn = f"{rng.randint(100000, 9999999)}"
        ssn = f"{rng.randint(100,899)}-{rng.randint(10,99)}-{rng.randint(1000,9999)}"
        email = f"{first.lower()}.{last.lower()}@example.org"
        age = rng.randint(21, 95)
        street = f"{rng.randint(10, 9999)} {rng.choice(STREETS)} {rng.choice(STREET_TYPES)}"
        zipcode = f"{rng.randint(10000, 99999)}"
        url = f"https://portal.example.org/records/{rng.randint(1000,9999)}"
        ip = f"10.{rng.randint(0,255)}.{rng.randint(0,255)}.{rng.randint(1,254)}"
        sex = rng.choice(["man", "woman"])

        variant = i % 8
        if variant == 0:
            b.add("Admission note: ")
            b.phi("NAME", f"{first} {last}")
            b.add(f", a ")
            b.phi("AGE", f"{age}-year-old")
            b.add(f" {sex}, presented on ")
            b.phi("DATE", date)
            b.add(" to ")
            b.phi("ORG", hospital)
            b.add(" in ")
            b.phi("LOCATION", f"{city}, {state}")
            b.add(". Contact: ")
            b.phi("PHONE", phone)
            b.add(", email ")
            b.phi("EMAIL", email)
            b.add(". MRN: ")
            b.phi("MRN", mrn)
            b.add(". Lives at ")
            b.phi("ADDRESS", street)
            b.add(", ZIP ")
            b.phi("ZIP", zipcode)
            b.add(f". Started metformin 500 mg daily; HbA1c 7.4% on admission {year}.")
        elif variant == 1:
            b.add("Discharge summary for patient ")
            b.phi("NAME", f"{first} {last}")
            b.add(", DOB ")
            b.phi("DATE", date)
            b.add(". Attending physician: Dr. ")
            b.phi("NAME", f"{doctor_first} {doctor_last}")
            b.add(" at ")
            b.phi("ORG", hospital)
            b.add(". Follow-up booked for ")
            b.phi("DATE", date)
            b.add(". Call ")
            b.phi("PHONE", phone)
            b.add(" if fever above 38.5 C. SSN on file: ")
            b.phi("SSN", ssn)
            b.add(". Room 415, blood pressure 130/85.")
        elif variant == 2:
            b.add("Referral letter. Dear Dr. ")
            b.phi("NAME", doctor_last)
            b.add(", I am referring ")
            b.phi("NAME", f"{first} {last}")
            b.add(", aged ")
            b.phi("AGE", str(age))
            b.add(", seen at ")
            b.phi("ORG", hospital)
            b.add(" on ")
            b.phi("DATE", date)
            b.add(". She reports two episodes of syncope. Chart: ")
            b.phi("URL", url)
            b.add(". MRN ")
            b.phi("MRN", mrn)
            b.add(". Kindly schedule a Holter monitor; take 1 tablet twice daily.")
        elif variant == 3:
            b.add("Clinic note. Patient ")
            b.phi("NAME", f"{first} {last}")
            b.add(" (")
            b.phi("AGE", f"{age} y/o")
            b.add(") checked in from ")
            b.phi("ADDRESS", street)
            b.add(", ")
            b.phi("LOCATION", f"{city}, {state}")
            b.add(". Portal login created for ")
            b.phi("EMAIL", email)
            b.add(" from IP ")
            b.phi("IP", ip)
            b.add(". Patient is a ")
            b.add(f"{age - 20}-year smoker with no allergies. Grade 2 fatty liver on ultrasound.")
        elif variant == 4:
            b.add("Operative report. Surgeon: Dr. ")
            b.phi("NAME", f"{doctor_first} {doctor_last}")
            b.add(". Facility: ")
            b.phi("ORG", hospital)
            b.add(", ")
            b.phi("LOCATION", f"{city}, {state}")
            b.add(". Date of procedure: ")
            b.phi("DATE", date)
            b.add(". Patient: ")
            b.phi("NAME", f"{first} {last}")
            b.add(", MRN ")
            b.phi("MRN", mrn)
            b.add(". Estimated blood loss 250 mL; EBL within normal limits.")
        elif variant == 5:
            b.add("Telephone encounter with ")
            b.phi("NAME", f"{first} {last}")
            b.add(" at ")
            b.phi("PHONE", phone)
            b.add(" on ")
            b.phi("DATE", date)
            b.add(". Confirmed address ")
            b.phi("ADDRESS", street)
            b.add(", ")
            b.phi("LOCATION", f"{city}, {state}")
            b.add(" ")
            b.phi("ZIP", zipcode)
            b.add(". SSN ")
            b.phi("SSN", ssn)
            b.add(", insurance ID W123456789. Discussed diet and exercise; weight 82 kg.")
        elif variant == 6:
            b.add("Radiology report for ")
            b.phi("NAME", f"{first} {last}")
            b.add(" (MRN ")
            b.phi("MRN", mrn)
            b.add("), seen at ")
            b.phi("ORG", hospital)
            b.add(" on ")
            b.phi("DATE", date)
            b.add(". Ordering doctor Dr. ")
            b.phi("NAME", doctor_last)
            b.add(". Chest X-ray reviewed at ")
            b.phi("URL", url)
            b.add(". Findings: 4 mm nodule in right lower lobe, no effusion. Follow up in 6 months.")
        else:
            b.add("Psychiatry intake: ")
            b.phi("NAME", f"{first} {last}")
            b.add(", ")
            b.phi("AGE", f"{age} years old")
            b.add(", referred by Dr. ")
            b.phi("NAME", f"{doctor_first} {doctor_last}")
            b.add(" at ")
            b.phi("ORG", hospital)
            b.add(". Lives at ")
            b.phi("ADDRESS", street)
            b.add(", ")
            b.phi("LOCATION", f"{city}, {state}")
            b.add(". Emergency contact: ")
            b.phi("EMAIL", email)
            b.add(", ")
            b.phi("PHONE", phone)
            b.add(". PHQ-9 score 14; started sertraline 50 mg. DOB ")
            b.phi("DATE", date)
            b.add(".")

        text, entities = b.build()
        notes.append({"id": f"note-{i:03d}", "text": text, "entities": entities})
    return notes


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "benchmark.jsonl"
    with out.open("w") as f:
        for note in make_notes():
            f.write(json.dumps(note) + "\n")
    print(f"wrote {out}")
