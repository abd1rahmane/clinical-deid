"""Run deid over a JSONL benchmark and print entity-level metrics.

Benchmark line format: {"id": "...", "text": "...", "entities": [{"start": 0, "end": 4, "label": "NAME", "text": "..."}]}
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from deid.engine import Span, detect, evaluate_spans, redact  # noqa: E402


def load(path):
    notes = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            gold = [Span(e["start"], e["end"], e["label"], e.get("text", "")) for e in obj["entities"]]
            notes.append((obj["id"], obj["text"], gold))
    return notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/benchmark.jsonl")
    ap.add_argument("--show-errors", action="store_true", help="print missed and extra entities")
    ap.add_argument("--redacted-out", help="write redacted notes as JSONL")
    args = ap.parse_args()

    notes = load(args.data)
    gold_docs = [g for _, _, g in notes]
    pred_docs = [detect(t) for _, t, _ in notes]
    m = evaluate_spans(gold_docs, pred_docs)

    print(f"notes: {len(notes)}  gold entities: {m['tp'] + m['fn']}  predicted: {m['tp'] + m['fp']}")
    print(f"precision: {m['precision']:.3f}  recall: {m['recall']:.3f}  F1: {m['f1']:.3f}")
    print(f"char leakage (gold PHI not covered): {m['leakage']:.3%}")
    print(f"extra redaction (predicted chars not PHI): {m['extra_redaction']:.3%}")
    print("per-label recall:")
    for label, rec in m["per_label_recall"].items():
        print(f"  {label:10s} {rec:.3f}")

    if args.show_errors:
        for (nid, text, gold), pred in zip(notes, pred_docs):
            missed = [g for g in gold if not any(p.label == g.label and p.start < g.end and g.start < p.end for p in pred)]
            extra = [p for p in pred if not any(p.label == g.label and p.start < g.end and g.start < p.end for g in gold)]
            for g in missed:
                print(f"MISS {nid} {g.label} {text[g.start:g.end]!r}")
            for p in extra:
                print(f"EXTRA {nid} {p.label} {text[p.start:p.end]!r}")
            # cross-label overlaps (e.g. ORG inside LOCATION)
            for g in gold:
                hit_other = [p for p in pred if p.label != g.label and p.start < g.end and g.start < p.end]
                if hit_other and g not in missed:
                    pass

    if args.redacted_out:
        with open(args.redacted_out, "w") as f:
            for (nid, text, _), pred in zip(notes, pred_docs):
                # re-render from spans so accepted/rejected output matches the metric
                out, cursor = [], 0
                for span in pred:
                    out.append(text[cursor:span.start])
                    out.append(f"[{span.label}]")
                    cursor = span.end
                out.append(text[cursor:])
                f.write(json.dumps({"id": nid, "redacted_text": "".join(out)}) + "\n")
        print(f"wrote {args.redacted_out}")


if __name__ == "__main__":
    main()
