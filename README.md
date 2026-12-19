# clinical-deid

Rule + lexicon PHI de-identification for clinical notes, with an entity-level evaluation harness.

Built as a runnable healthcare-NLP proof of concept: detect 13 PHI types, replace them with typed placeholders, and measure recall and residual PHI leakage per label instead of claiming "it redacts."

```python
from deid import redact

redact("Dr. Alice Morgan (72-year-old), MRN: 1234567, seen 05/12/2023. Call 617-555-0123.")
# 'Dr. [NAME] ([AGE]), [MRN], seen [DATE]. Call [PHONE].'
```

## Results

Two test sets, both included in `data/`:

| Set | Notes | Gold entities | Precision | Recall | F1 | Char leakage |
|---|---:|---:|---:|---:|---:|---:|
| `benchmark.jsonl` (format regression) | 80 | 580 | 1.000 | 1.000 | 1.000 | 0.00% |
| `holdout.jsonl` (format drift) | 5 | 33 | 1.000 | 0.848 | 0.918 | 12.12% |

Per-label recall on the format-drift holdout:

| Label | Recall | | Label | Recall |
|---|---:|---|---|---:|
| EMAIL, URL, IP, SSN, ZIP, ORG, ADDRESS, AGE, LOCATION | 1.000 | | NAME | 0.875 |
| PHONE | 0.750 | | DATE | 0.500 |
| MRN | 0.000 | | | |

**How to read this.** The 80-note benchmark is generated from the same identifier formats the regexes target, so 1.000 is a regression check — not a generalisation estimate. The 5-note holdout uses hand-written format shifts (day-month-year dates, ordinal dates, unseparated phone numbers, unbracketed chart numbers, an unlisted sentence-initial name) and shows the real gap: 12.1% of gold PHI characters remain uncovered, all from formats outside the current rules. No real patient data was used; the next evaluation step is an i2b2/n2c2 de-identification corpus under a data-use agreement.

## What it detects

13 labels: `NAME`, `DATE`, `AGE`, `PHONE`, `EMAIL`, `MRN`, `SSN`, `ADDRESS`, `LOCATION`, `ORG`, `ZIP`, `URL`, `IP`.

- **Regex patterns** (`deid/patterns.py`) for structured identifiers: dates, phones, MRNs, SSNs, emails, URLs, IPs, ZIPs, street addresses, hospitals, city/state pairs.
- **Name context rules** (`deid/engine.py`) for titles (`Dr.`, `Mr.`), patient/relative labels, and a small demo lexicon (`deid/lexicon.py`).
- **Overlap resolution** keeps non-overlapping spans, preferring structured identifiers and longer matches; MRN spans report the identifier value only.
- **Clinical distractors stay untouched**: doses (`metformin 500 mg`), labs (`HbA1c 7.4%`), vitals (`BP 130/85`), `grade 2`, room numbers, weights.

## Usage

No third-party dependencies (Python 3.10+ standard library).

```bash
python3 -m unittest discover -s tests -v
python3 -m deid.evaluate --data data/benchmark.jsonl --show-errors
python3 -m deid.evaluate --data data/holdout.jsonl --show-errors
python3 -m deid.evaluate --data data/benchmark.jsonl --redacted-out /tmp/redacted.jsonl
```

Regenerate the synthetic benchmark / holdout:

```bash
python3 data/make_benchmark.py
python3 data/make_holdout.py
```

## Metric definitions

- A predicted entity is a true positive when it has the same label as a gold entity and the spans overlap (one-to-one matching). Precision/recall/F1 are micro-averaged over entities.
- `leakage` is the share of gold-entity characters covered by no predicted span of any label.
- `extra_redaction` is the share of predicted characters overlapping no gold entity.

## Known limits

- Synthetic benchmark and hand-written holdout only; **not validated on real PHI** and not a HIPAA compliance tool.
- Misses non-US date formats (`12 May 2023`), ordinal dates, unseparated phone numbers, and identifiers without a known prefix (e.g. `Chart #A99881`).
- Out-of-lexicon names at sentence start with no title/context word are missed.
- Fixed lexicon; no NER model or contextual disambiguation yet. Swapping `deid/lexicon.py` for a licensed provider/hospital directory is the intended production integration point.
- `[AGE]` redacts ages under 90 too (stricter than HIPAA Safe Harbor, intentionally).

## Structure

```
deid/
  patterns.py   ordered regexes for structured PHI
  lexicon.py    demo names, cities, hospitals
  engine.py     detect / redact / evaluate_spans
  evaluate.py   CLI on JSONL benchmarks
data/
  make_benchmark.py  generator for the 80-note regression set
  make_holdout.py    hand-written format-drift set
tests/test_deid.py   unit + regression tests
```
