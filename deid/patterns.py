"""Ordered regex patterns for structured PHI identifiers."""
import re

# (label, compiled regex). Order is priority for overlap resolution.
PATTERNS = [
    ("EMAIL", re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")),
    ("URL", re.compile(r"(?:https?://|www\.)[^\s<>)\]]+")),
    ("SSN", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("MRN", re.compile(r"\b(?:MRN|MR|Medical Record(?:\s+(?:Number|No\.?))?)\s*[:#]?\s*(?P<val>[A-Z]?\d[\d-]{4,})\b", re.I)),
    ("PHONE", re.compile(r"(?:\+\d{1,3}[\s.-]?)?(?:\(\d{3}\)|\d{3})[\s.-]\d{3}[\s.-]\d{4}\b")),
    ("IP", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
    ("DATE", re.compile(
        r"\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|"
        r"Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+\d{1,2},?\s+(?:19|20)\d{2}\b"
        r"|\b\d{1,2}/\d{1,2}/(?:19|20)?\d{2}\b"
        r"|\b(?:19|20)\d{2}-\d{2}-\d{2}\b"
        r"|\b\d{1,2}-(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)-\d{4}\b")),
    ("AGE", re.compile(r"\b(?:\d{1,3})[- ]?(?:years?[- ]old|y/o|yo)\b|\b(?:age[ds]?|aged)\s*[:=]?\s*\d{1,3}\b", re.I)),
    ("ZIP", re.compile(r"\b\d{5}(?:-\d{4})?\b")),
    ("ADDRESS", re.compile(
        r"\b\d{1,5}\s+(?:[A-Z][a-z]+\s+){1,3}"
        r"(?:St(?:reet)?|Ave(?:nue)?|Rd|Road|Blvd|Boulevard|Ln|Lane|Dr|Drive|Ct|Court|Way|Cir(?:cle)?|Pl(?:ace)?)\.?\b")),
    ("ORG", re.compile(
        r"\b(?:[A-Z][A-Za-z&.'-]*\s+){1,4}(?:Hospital|Medical Center|Clinic|Health System|Health Center|"
        r"Cancer Center|University|Institute|Pharmacy|Laboratories|Lab)\b")),
    ("LOCATION", re.compile(
        r"\b[A-Z][A-Za-z.'-]+(?:\s[A-Z][A-Za-z.'-]+)?,\s"
        r"(?:A[LKZR]|C[AOT]|D[EC]|FL|GA|HI|I[DLNA]|K[SY]|LA|M[EDAINSOT]|N[EVHJMYCD]|OH|OK|OR|PA|RI|S[CD]|T[NX]|UT|V[TA]|W[AVIY])\b")),
]
