"""Rule + lexicon PHI detection for clinical notes (proof-of-concept)."""
from .engine import Span, detect, redact, evaluate_spans

__all__ = ["Span", "detect", "redact", "evaluate_spans"]
