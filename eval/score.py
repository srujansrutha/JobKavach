"""Score one or more prediction files against the held-out test set.

  python eval/score.py base jobkavach            # names of eval/preds/<name>.jsonl
Writes eval/results.json and eval/results.md (a table you can paste into the README / model card).

Invalid or unparseable JSON counts as a wrong answer.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from jobkavach_common import VERDICTS, normalise_verdict, parse_output  # noqa: E402

TEST = ROOT / "data" / "processed" / "test.jsonl"
PREDS = ROOT / "eval" / "preds"


def f1_macro(gold, pred) -> float:
    f1s = []
    for c in VERDICTS:
        tp = sum(g == c and p == c for g, p in zip(gold, pred))
        fp = sum(g != c and p == c for g, p in zip(gold, pred))
        fn = sum(g == c and p != c for g, p in zip(gold, pred))
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1s.append(2 * prec * rec / (prec + rec) if prec + rec else 0.0)
    return sum(f1s) / len(f1s)


def score(test: dict, preds: dict) -> dict:
    ids = [i for i in test if i in preds]
    gold = [test[i]["verdict"] for i in ids]
    objs = [parse_output(preds[i]) for i in ids]
    pred = [normalise_verdict(o) for o in objs]

    def rate(num, den):
        return round(100 * num / den, 1) if den else None

    scam_idx = [k for k, g in enumerate(gold) if g == "scam"]
    legit_idx = [k for k, g in enumerate(gold) if g == "legit"]
    res = {
        "n": len(ids),
        "json_valid_%": rate(sum(o is not None for o in objs), len(ids)),
        "verdict_acc_%": rate(sum(g == p for g, p in zip(gold, pred)), len(ids)),
        "macro_f1_%": round(100 * f1_macro(gold, pred), 1),
        # did we warn the user (scam OR suspicious) when it was really a scam?
        "scam_caught_%": rate(sum(pred[k] in ("scam", "suspicious") for k in scam_idx), len(scam_idx)),
        # real jobs wrongly called a scam
        "legit_false_alarm_%": rate(sum(pred[k] == "scam" for k in legit_idx), len(legit_idx)),
        # genuine jobs that got any warning (scam or suspicious): what a user would experience as a false alarm
        "legit_flagged_%": rate(sum(pred[k] in ("scam", "suspicious") for k in legit_idx), len(legit_idx)),
        "scam_type_acc_%": rate(sum((objs[k] or {}).get("scam_type") == test[ids[k]]["scam_type"] for k in scam_idx),
                                len(scam_idx)),
    }
    by_src = defaultdict(lambda: [0, 0])
    for i, g, p in zip(ids, gold, pred):
        s = test[i]["source"]
        by_src[s][0] += g == p
        by_src[s][1] += 1
    res["verdict_acc_by_source_%"] = {s: rate(a, b) for s, (a, b) in sorted(by_src.items())}
    return res


def main() -> None:
    names = sys.argv[1:] or sorted(p.stem for p in PREDS.glob("*.jsonl"))
    test = {r["id"]: r for r in (json.loads(l) for l in TEST.open(encoding="utf-8") if l.strip())}
    results = {}
    for n in names:
        preds = {}
        for l in (PREDS / f"{n}.jsonl").open(encoding="utf-8"):
            if l.strip():
                d = json.loads(l)
                preds[d["id"]] = d["output"]
        results[n] = score(test, preds)

    (ROOT / "eval" / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    cols = ["n", "json_valid_%", "verdict_acc_%", "macro_f1_%", "scam_caught_%", "legit_false_alarm_%",
            "legit_flagged_%", "scam_type_acc_%"]
    lines = ["| model | " + " | ".join(cols) + " |", "|---" * (len(cols) + 1) + "|"]
    for n, r in results.items():
        lines.append(f"| {n} | " + " | ".join(str(r[c]) for c in cols) + " |")
    srcs = sorted({s for r in results.values() for s in r["verdict_acc_by_source_%"]})
    lines += ["", "Verdict accuracy by test source (%)", "", "| model | " + " | ".join(srcs) + " |",
              "|---" * (len(srcs) + 1) + "|"]
    for n, r in results.items():
        lines.append(f"| {n} | " + " | ".join(str(r["verdict_acc_by_source_%"].get(s)) for s in srcs) + " |")
    md = "\n".join(lines)
    (ROOT / "eval" / "results.md").write_text(md + "\n", encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
