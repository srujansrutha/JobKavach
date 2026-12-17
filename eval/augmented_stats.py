"""Download the AutoScientist-augmented training set and count verdicts / scam types / sources.

Used to cross-check the Adaption Visualize answers against ground truth.
  python eval/augmented_stats.py 75dfc4be-9302-42ba-9138-496b085c29f0
"""
import json
import sys
from collections import Counter
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
from adaption import Adaption  # noqa: E402

ds_id = sys.argv[1]
out = ROOT / "data" / "processed" / f"augmented_{ds_id[:8]}.jsonl"
c = Adaption()
resp = c.datasets.download(ds_id, file_format="jsonl")
out.write_bytes(resp.read())
rows = [json.loads(l) for l in out.open(encoding="utf-8") if l.strip()]
print("rows:", len(rows))
print("columns:", sorted(rows[0].keys()))

verdicts, types, json_ok = Counter(), Counter(), 0
for r in rows:
    comp = r.get("enhanced_completion") or r.get("completion") or r.get("original_completion") or ""
    try:
        obj = json.loads(comp)
        json_ok += 1
        verdicts[obj.get("verdict")] += 1
        if obj.get("verdict") == "scam":
            types[obj.get("scam_type")] += 1
    except Exception:
        verdicts["(not our JSON format)"] += 1
print("completions in JobKavach JSON format:", json_ok)
print("verdicts:", dict(verdicts.most_common()))
print("scam types:", dict(types.most_common()))
src = Counter(r.get("source") or r.get("row_source") or r.get("origin") or "-" for r in rows)
print("source field:", dict(src.most_common(6)))
