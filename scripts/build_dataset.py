"""Build JobKavach train and held-out test sets.

Usage (from the JobKavach folder):
    python scripts/build_dataset.py          # v1 targets -> data/processed/
    python scripts/build_dataset.py --v2     # message-specific flags/advice -> data/processed_v2/

Inputs
    data/raw/fake_job_postings.csv   EMSCAD (CC0), real postings labelled fraudulent 0/1
    data/curated_test.jsonl          hand-written, hand-checked test messages (optional)
Outputs
    data/processed/train.csv         prompt, completion + metadata  -> upload to Adaption
    data/processed/test.jsonl        held-out rows with gold labels -> eval only, never trained on
    data/processed/stats.json        counts per source / verdict / type
"""
from __future__ import annotations

import html
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jobkavach_common import RED_FLAGS, build_completion, build_prompt  # noqa: E402
from synthetic_india import ADVICE, generate  # noqa: E402
from specifics import advice_v2, flags_v2  # noqa: E402

TARGETS = "v2" if "--v2" in sys.argv else "v1"

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "fake_job_postings.csv"
CURATED = ROOT / "data" / "curated_test.jsonl"
OUT = ROOT / "data" / ("processed_v2" if "--v2" in sys.argv else "processed")
SEED = 42

# ------------------------------------------------------------------ EMSCAD
TOKEN_RE = [(re.compile(r"#URL_[0-9a-f]+#"), "[link]"),
            (re.compile(r"#EMAIL_[0-9a-f]+#"), "[email]"),
            (re.compile(r"#PHONE_[0-9a-f]+#"), "[phone]")]


def clean(text, limit: int) -> str:
    if not isinstance(text, str) or not text.strip():
        return ""
    text = html.unescape(text)
    for rx, rep in TOKEN_RE:
        text = rx.sub(rep, text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > limit:
        cut = text[:limit]
        text = cut[: cut.rfind(" ")] + " ..." if " " in cut else cut
    return text


def emscad_message(row) -> str:
    parts = [f"Job title: {clean(row.title, 120)}"]
    if clean(row.location, 80):
        parts.append(f"Location: {clean(row.location, 80)}")
    if clean(row.salary_range, 30):
        parts.append(f"Salary: {clean(row.salary_range, 30)}")
    if clean(row.employment_type, 40):
        parts.append(f"Employment type: {clean(row.employment_type, 40)}")
    parts.append(f"About the company: {clean(row.company_profile, 350) or 'Not provided'}")
    parts.append(f"Description: {clean(row.description, 900)}")
    req = clean(row.requirements, 350)
    parts.append(f"Requirements: {req or 'Not provided'}")
    ben = clean(row.benefits, 200)
    if ben:
        parts.append(f"Benefits: {ben}")
    return "\n".join(parts)


KW = {
    "easy_wfh": re.compile(r"data entry|work (from|at) home|home[- ]based|typing", re.I),
    "unrealistic_pay": re.compile(r"\$\s?\d+[,\d]*\s*(per|/|an?)\s*(hour|hr|day|week)|weekly pay|paid (daily|weekly)|"
                                  r"earn (up to|over|\$)|unlimited (income|earning)", re.I),
    "no_skills": re.compile(r"no experience (needed|necessary|required)|no skills|anyone can", re.I),
    "money_handling": re.compile(r"bank account|wire transfer|western union|money ?gram|payment processing|"
                                 r"cash(ier)? check|money transfer", re.I),
    "urgency": re.compile(r"\burgent(ly)?\b|immediate start|start immediately|asap", re.I),
}


def emscad_flags(row, msg: str) -> list[str]:
    flags = []
    if not clean(row.company_profile, 10):
        flags.append("no_company_details")
    body = " ".join(str(x) for x in [row.description, row.requirements, row.benefits] if isinstance(x, str))
    body = clean(body, 100000)
    if "[email]" in body or "[phone]" in body:
        flags.append("direct_contact")
    for k, rx in KW.items():
        if rx.search(msg):
            flags.append(k)
    if not clean(row.requirements, 10):
        flags.append("vague_requirements")
    return flags


def emscad_rows(df: pd.DataFrame, r: random.Random) -> list[dict]:
    out = []
    for row in df.itertuples(index=False):
        msg = emscad_message(row)
        if row.fraudulent == 1:
            keys = emscad_flags(row, msg) or ["vague_requirements"]
            out.append({
                "source": "emscad", "archetype": "emscad_fraud", "channel": "Job portal posting",
                "message": msg, "verdict": "scam", "scam_type": "fraudulent_posting",
                "red_flags": [RED_FLAGS[k] for k in keys],
                "risk_score": max(70, min(95, 70 + 5 * len(keys) + r.randint(-2, 2))),
                "advice": r.choice(ADVICE["fraudulent_posting"]),
                "emscad_job_id": int(row.job_id),
            })
            if TARGETS == "v2":
                out[-1]["red_flags"] = flags_v2(keys, msg)
                out[-1]["advice"] = advice_v2("scam", "fraudulent_posting", keys, msg)
        else:
            out.append({
                "source": "emscad", "archetype": "emscad_legit", "channel": "Job portal posting",
                "message": msg, "verdict": "legit", "scam_type": "none", "red_flags": [],
                "risk_score": r.randint(3, 18), "advice": r.choice(ADVICE["legit"]),
                "emscad_job_id": int(row.job_id),
            })
            if TARGETS == "v2":
                out[-1]["advice"] = advice_v2("legit", "none", [], msg)
    return out


def main() -> None:
    r = random.Random(SEED)
    OUT.mkdir(parents=True, exist_ok=True)

    # ---- EMSCAD split (test rows held out first)
    df = pd.read_csv(RAW)
    df = df[df.description.fillna("").str.len() > 50].copy()
    # EMSCAD contains re-posted duplicates; drop them so none can sit in both splits
    df["_msg"] = [emscad_message(x) for x in df.itertuples(index=False)]
    df = df.drop_duplicates(subset=["_msg"]).drop(columns=["_msg"])
    fraud = df[df.fraudulent == 1].sample(frac=1, random_state=SEED)
    legit = df[df.fraudulent == 0].sample(frac=1, random_state=SEED)
    test_fraud, train_fraud = fraud.iloc[:50], fraud.iloc[50:]
    test_legit = legit.iloc[:100]
    # hard negatives: legit posts with no company profile or no logo, then the rest
    pool = legit.iloc[100:]
    hard = pool[(pool.company_profile.isna()) | (pool.has_company_logo == 0)]
    easy = pool.drop(hard.index)
    train_legit = pd.concat([hard.iloc[:700], easy.iloc[:1000]])

    train_rows = emscad_rows(pd.concat([train_fraud, train_legit]), r)
    test_rows = emscad_rows(pd.concat([test_fraud, test_legit]), r)

    # ---- synthetic India (test uses templates never seen in training)
    train_rows += generate("train", {"scam": 170, "suspicious": 110, "legit": 140}, seed=SEED, targets=TARGETS)
    test_rows += generate("test", {"scam": 12, "suspicious": 10, "legit": 8}, seed=SEED + 1, targets=TARGETS)

    # ---- curated hand-checked test set
    if CURATED.exists():
        with CURATED.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    row = json.loads(line)
                    row.setdefault("source", "curated")
                    row.setdefault("archetype", "curated")
                    test_rows.append(row)

    # ---- guard against leakage: no test message may appear in train
    train_msgs = {x["message"] for x in train_rows}
    leaked = [x for x in test_rows if x["message"] in train_msgs]
    assert not leaked, f"{len(leaked)} test rows leaked into train"

    r.shuffle(train_rows)
    for i, x in enumerate(train_rows):
        x["id"] = f"train-{i:05d}"
    for i, x in enumerate(test_rows):
        x["id"] = f"test-{i:04d}"

    train_df = pd.DataFrame([{
        "id": x["id"],
        "prompt": build_prompt(x["message"], x["channel"]),
        "completion": build_completion(x["verdict"], x["risk_score"], x["scam_type"], x["red_flags"], x["advice"]),
        "source": x["source"], "archetype": x["archetype"], "verdict": x["verdict"], "scam_type": x["scam_type"],
    } for x in train_rows])
    train_df.to_csv(OUT / "train.csv", index=False, encoding="utf-8")
    # A raw-message version for the public dataset card / Kaggle dataset
    pd.DataFrame(train_rows).to_json(OUT / "train_raw.jsonl", orient="records", lines=True, force_ascii=False)

    with (OUT / "test.jsonl").open("w", encoding="utf-8") as f:
        for x in test_rows:
            x = dict(x)
            x["prompt"] = build_prompt(x["message"], x["channel"])
            f.write(json.dumps(x, ensure_ascii=False) + "\n")

    stats = {
        "train_rows": len(train_rows),
        "test_rows": len(test_rows),
        "train_by_source": Counter(x["source"] for x in train_rows),
        "train_by_verdict": Counter(x["verdict"] for x in train_rows),
        "train_by_scam_type": Counter(x["scam_type"] for x in train_rows),
        "test_by_source": Counter(x["source"] for x in test_rows),
        "test_by_verdict": Counter(x["verdict"] for x in test_rows),
        "prompt_chars_p95": int(train_df.prompt.str.len().quantile(0.95)),
        "completion_chars_p95": int(train_df.completion.str.len().quantile(0.95)),
    }
    (OUT / "stats.json").write_text(json.dumps(stats, indent=2, default=dict), encoding="utf-8")
    print(json.dumps(stats, indent=2, default=dict))


if __name__ == "__main__":
    main()
