"""Fill the final benchmark numbers into README.md, the model card and the social posts.

  python release/fill_results.py --base kaggle_base --ft kaggle_run1 --win 0.404 --run-id ca5d811d

Reads eval/results.json (written by eval/score.py). Replaces the RESULTS_TABLE, WIN_RATE,
BASE%/FT% placeholders. Writes release/MODEL_CARD.filled.md for the Hugging Face repo.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COLS = [("verdict_acc_%", "Verdict accuracy"), ("macro_f1_%", "Macro-F1"), ("scam_caught_%", "Scams caught"),
        ("legit_flagged_%", "Genuine jobs flagged (scam or suspicious) ↓"),
        ("legit_false_alarm_%", "Genuine jobs called scam ↓"), ("scam_type_acc_%", "Scam type correct"),
        ("json_valid_%", "Valid JSON")]


def table(res: dict, base: str, ft: str) -> str:
    b, f = res[base], res[ft]
    lines = ["| Metric (%) | Qwen3.5 4B base | **JobKavach 4B** | Change |", "|---|---|---|---|"]
    for k, label in COLS:
        d = round(f[k] - b[k], 1)
        lower_better = "↓" in label
        ft_better = (f[k] < b[k]) if lower_better else (f[k] > b[k])
        bs, fs = (str(b[k]), f"**{f[k]}**") if ft_better else ((f"**{b[k]}**", str(f[k])) if d else (str(b[k]), str(f[k])))
        lines.append(f"| {label} | {bs} | {fs} | {'+' if d > 0 else ''}{d} |")
    srcs = sorted(f["verdict_acc_by_source_%"])
    lines += ["", "Verdict accuracy by test slice (%):", "",
              "| Slice | Base | JobKavach |", "|---|---|---|"]
    names = {"emscad": "Real postings (EMSCAD)", "synthetic_india": "India messages, unseen templates",
             "curated": "Hand-written"}
    for s in srcs:
        bv, fv = b["verdict_acc_by_source_%"][s], f["verdict_acc_by_source_%"][s]
        lines.append(f"| {names.get(s, s)} | {('**%s**' % bv) if bv > fv else bv} | {('**%s**' % fv) if fv > bv else fv} |")
    return "\n".join(lines)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--base", required=True)
    p.add_argument("--ft", required=True)
    p.add_argument("--win", type=float, required=True, help="AutoScientist best_win_rate, e.g. 0.404")
    p.add_argument("--run-id", default="")
    a = p.parse_args()

    res = json.loads((ROOT / "eval" / "results.json").read_text(encoding="utf-8"))
    tbl = table(res, a.base, a.ft)
    win = f"{a.win * 100:.1f}%" + (f" (AutoScientist run `{a.run_id}`)" if a.run_id else "")
    b, f = res[a.base], res[a.ft]

    for rel in ["README.md", "release/MODEL_CARD.md"]:
        path = ROOT / rel
        t = path.read_text(encoding="utf-8").replace("RESULTS_TABLE", tbl).replace("WIN_RATE", win)
        out = path if rel == "README.md" else ROOT / "release" / "MODEL_CARD.filled.md"
        out.write_text(t, encoding="utf-8")
        print("filled", out.relative_to(ROOT))

    sp = ROOT / "release" / "social_posts.md"
    t = sp.read_text(encoding="utf-8")
    for metric, label in [("scam_caught_%", "Scams caught"), ("verdict_acc_%", "Verdict accuracy"),
                          ("macro_f1_%", "Macro-F1")]:
        t = re.sub(rf"({re.escape(label)}: )BASE% → FT%", rf"\g<1>{b[metric]}% → {f[metric]}%", t)
    t = t.replace("Valid structured output: BASE% → FT%",
                  f"Scam type identified: {b['scam_type_acc_%']}% → {f['scam_type_acc_%']}%")
    t = t.replace("Scams caught: BASE% → FT%", f"Scams caught: {b['scam_caught_%']}% → {f['scam_caught_%']}%")
    t = t.replace("Win rate vs base: WIN_RATE",
                  f"Genuine jobs wrongly flagged: {b['legit_flagged_%']}% → {f['legit_flagged_%']}%")
    t = t.replace("WIN_RATE", f"{a.win * 100:.1f}%")
    t = (t.replace("HF_LINK", "https://huggingface.co/srujansrutha/jobkavach-qwen3.5-4b")
          .replace("KAGGLE_LINK", "https://www.kaggle.com/datasets/jsrujanvishwakarma/jobkavach-india-job-scams")
          .replace("GITHUB_LINK", "https://github.com/srujansrutha/JobKavach"))
    (ROOT / "release" / "social_posts.filled.md").write_text(t, encoding="utf-8")
    print("filled release/social_posts.filled.md")
    print("\n" + tbl)


if __name__ == "__main__":
    main()
