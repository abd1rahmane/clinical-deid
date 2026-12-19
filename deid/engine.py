"""Hybrid PHI detection: regex patterns, lexicon matches and name context rules."""
from dataclasses import dataclass
import re

from .lexicon import CITIES, FULL_NAMES, HOSPITALS, LAST_NAMES
from .patterns import PATTERNS


@dataclass(frozen=True)
class Span:
    start: int
    end: int
    label: str
    text: str


def _overlaps(a, b):
    return a.start < b.end and b.start < a.end


# Title / patient-name context, e.g. "Dr. Alice Morgan", "Patient: Robert Chen"
_NAME_CTX = re.compile(
    r"(?:\b(?:Dr|Doctor|Prof|Professor|Mr|Mrs|Ms|Miss|Mx)\.?\s+|"
    r"\b(?:patient|pt|name|spouse|daughter|son|wife|husband|mother|father)\s*[:=]?\s+)"
    r"((?:[A-Z][a-zA-Z'’-]+)(?:\s+[A-Z][a-zA-Z'’-]+){0,2})"
)
# Standalone known full names, e.g. "Alice Morgan"
_FULL_NAME_RE = re.compile(r"\b(?:" + "|".join(re.escape(n) for n in FULL_NAMES) + r")\b", re.I)
# Surname directly after a title, e.g. "Dr. Patel"
_TITLE_SURNAME = re.compile(
    r"\b(?:Dr|Doctor|Prof|Professor|Mr|Mrs|Ms|Miss|Mx)\.?\s+("
    + "|".join(re.escape(n) for n in LAST_NAMES) + r")\b"
)


def detect(text: str) -> list[Span]:
    """Return non-overlapping PHI spans sorted by start offset."""
    candidates: list[tuple[int, Span]] = []

    for priority, (label, pattern) in enumerate(PATTERNS):
        for m in pattern.finditer(text):
            start, end = m.span("val") if "val" in pattern.groupindex else m.span()
            if end > start:
                candidates.append((priority, Span(start, end, label, text[start:end])))

    # Lexicon hospitals and cities (case-sensitive to avoid common-word hits)
    for term in HOSPITALS:
        for m in re.finditer(re.escape(term), text):
            candidates.append((len(PATTERNS) + 1, Span(m.start(), m.end(), "ORG", m.group(0))))
    for city in CITIES:
        for m in re.finditer(r"\b" + re.escape(city) + r"\b", text):
            candidates.append((len(PATTERNS) + 2, Span(m.start(), m.end(), "LOCATION", m.group(0))))

    # Name context rules (priority just after structured identifiers, overriding cities/full names)
    name_prio = len(PATTERNS) - 1
    for m in _NAME_CTX.finditer(text):
        group = m.group(1)
        # Do not treat sentence-leading words or clinical role words as names
        if group.lower() in {"patient", "name", "the", "this"}:
            continue
        start = m.start(1)
        end = m.end(1)
        # Trim trailing words that belong to the sentence after a name
        tokens = group.split()
        while tokens and tokens[-1].lower().rstrip(".,") in {"reports", "presented", "was", "is", "has", "with", "seen", "reviewed", "states"}:
            tokens.pop()
        if not tokens:
            continue
        trimmed = " ".join(tokens)
        end = start + len(trimmed)
        candidates.append((name_prio, Span(start, end, "NAME", text[start:end])))
    for m in _TITLE_SURNAME.finditer(text):
        candidates.append((name_prio, Span(m.start(1), m.end(1), "NAME", m.group(1))))
    for m in _FULL_NAME_RE.finditer(text):
        candidates.append((len(PATTERNS) + 3, Span(m.start(), m.end(), "NAME", m.group(0))))

    # Greedy select by start offset; at the same start, take the longest span;
    # overlapping lower-priority spans are dropped.
    candidates.sort(key=lambda item: (item[0], -len(item[1].text)))
    chosen: list[Span] = []
    for _, span in sorted(candidates, key=lambda item: (item[0], -len(item[1].text))):
        if not any(_overlaps(span, kept) for kept in chosen):
            chosen.append(span)
    # Prefer earliest-start, then longest, when a lower-priority span was selected first
    result: list[Span] = []
    for span in sorted(chosen, key=lambda s: (s.start, -(s.end - s.start))):
        if not any(_overlaps(span, kept) for kept in result):
            result.append(span)
    return sorted(result, key=lambda s: s.start)


def redact(text: str, replacement: str = "[{label}]") -> str:
    """Replace every detected PHI span with a label placeholder."""
    spans = detect(text)
    out = []
    cursor = 0
    for span in spans:
        out.append(text[cursor:span.start])
        out.append(replacement.format(label=span.label))
        cursor = span.end
    out.append(text[cursor:])
    return "".join(out)


def evaluate_spans(gold_docs, pred_docs, labels=None):
    """Entity-level precision / recall / F1.

    A prediction matches a gold entity when the labels are equal and the spans
    overlap. `leakage` is the share of gold-entity characters covered by no
    prediction of any label; `extra_redaction` is the share of predicted
    characters that overlap no gold entity.
    """
    tp = fp = fn = 0
    gold_chars = leaked_chars = pred_chars = extra_chars = 0
    per_label = {}
    for gold, pred in zip(gold_docs, pred_docs):
        unmatched = list(gold)
        matched_pred = []
        for p in pred:
            hit = next((i for i, g in enumerate(unmatched) if g.label == p.label and g.start < p.end and p.start < g.end), None)
            if hit is None:
                fp += 1
            else:
                tp += 1
                matched_pred.append(p)
                unmatched.pop(hit)
                per_label.setdefault(p.label, {"tp": 0, "fn": 0})["tp"] += 1
        fn += len(unmatched)
        for g in unmatched:
            per_label.setdefault(g.label, {"tp": 0, "fn": 0})["fn"] += 1
        for g in gold:
            gold_chars += max(0, g.end - g.start)
            covered = max((min(g.end, p.end) - max(g.start, p.start) for p in pred), default=0)
            leaked_chars += max(0, g.end - g.start - max(0, covered))
        for p in pred:
            pred_chars += max(0, p.end - p.start)
            covered = max((min(g.end, p.end) - max(g.start, p.start) for g in gold), default=0)
            extra_chars += max(0, p.end - p.start - max(0, covered))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    per_label_recall = {
        label: v["tp"] / (v["tp"] + v["fn"]) if v["tp"] + v["fn"] else 0.0
        for label, v in sorted(per_label.items())
    }
    return {
        "tp": tp, "fp": fp, "fn": fn,
        "precision": precision, "recall": recall, "f1": f1,
        "leakage": leaked_chars / gold_chars if gold_chars else 0.0,
        "extra_redaction": extra_chars / pred_chars if pred_chars else 0.0,
        "per_label_recall": per_label_recall,
    }
