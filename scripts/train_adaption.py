"""Upload the JobKavach dataset to Adaption and train with AutoScientist.

Reads ADAPTION_API_KEY from JobKavach/.env (never commit that file).

Steps (run from the JobKavach folder):
    python scripts/train_adaption.py models                 # list model IDs, pick Llama 3.2 3B
    python scripts/train_adaption.py upload                 # upload data/processed/train.csv
    python scripts/train_adaption.py estimate --domain 12000 --general 5000   # credit estimate for augmentation
    python scripts/train_adaption.py launch --model <id> --domain 12000 --general 5000
    python scripts/train_adaption.py status                 # poll: status, win rate
    python scripts/train_adaption.py download               # best checkpoint -> release/best-checkpoint-<run>.tgz
    Add --data processed_v2 before the command to work on the v2 dataset (own state file).

IDs are saved in data/processed/adaption_state.json so every step can be re-run.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

from adaption import Adaption  # noqa: E402

# --data processed_v2 switches every path (and the state file) to the v2 dataset
DATA_DIR = ROOT / "data" / "processed"
STATE = DATA_DIR / "adaption_state.json"
TRAIN = DATA_DIR / "train.csv"
UPLOAD = DATA_DIR / "train_upload.csv"


def set_data_dir(name: str) -> None:
    global DATA_DIR, STATE, TRAIN, UPLOAD
    DATA_DIR = ROOT / "data" / name
    STATE, TRAIN, UPLOAD = DATA_DIR / "adaption_state.json", DATA_DIR / "train.csv", DATA_DIR / "train_upload.csv"


def load_state() -> dict:
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def save_state(**kw) -> dict:
    s = load_state()
    s.update(kw)
    STATE.write_text(json.dumps(s, indent=2))
    return s


def dump(obj) -> str:
    if hasattr(obj, "model_dump"):
        obj = obj.model_dump()
    return json.dumps(obj, indent=2, default=str)


def cmd_models(c: Adaption, a) -> None:
    print(dump(c.autoscientist.list_models()))


def cmd_upload(c: Adaption, a) -> None:
    df = pd.read_csv(TRAIN)
    df[["prompt", "completion"]].to_csv(UPLOAD, index=False, encoding="utf-8")
    print(f"Uploading {len(df)} rows from {UPLOAD.name} ...")
    resp = c.datasets.upload_file(
        UPLOAD,
        name=a.name or ("jobkavach-india-job-scams-" + ("v2" if "v2" in DATA_DIR.name else "v1")),
        processing_mode="raw",
        column_mapping={"prompt": "prompt", "completion": "completion"},
    )
    ds_id = getattr(resp, "dataset_id", None) or getattr(resp, "id", None)
    print(dump(resp))
    save_state(dataset_id=ds_id)
    print("Waiting for the dataset to finish processing ...")
    while True:
        st = c.datasets.get_status(ds_id)
        status = getattr(st, "status", None)
        rows = getattr(st, "row_count", None)
        print(f"  status={status} row_count={rows}")
        if status == "failed":
            sys.exit("Dataset processing failed: " + dump(st))
        if rows:
            break
        time.sleep(5)
    print(f"Dataset ready: {ds_id} ({rows} rows)")


def cmd_estimate(c: Adaption, a) -> None:
    ds = load_state()["dataset_id"]
    print(dump(c.datasets.augment(ds, domain_rows=a.domain, general_rows=a.general, estimate=True)))
    try:
        print(dump(c.autoscientist.recommend_hyperparams(
            dataset_id=ds, model=a.model, augmentation_domain_rows=a.domain,
            augmentation_general_rows=a.general)))
    except Exception as e:  # model may be required / optional depending on SDK version
        print("recommend_hyperparams:", e)


def cmd_launch(c: Adaption, a) -> None:
    s = load_state()
    kw = dict(
        dataset_id=s["dataset_id"],
        training_method="instruction",
        # column_mapping omitted: the platform validates it against the ingested schema and infers it itself
        max_iterations=a.max_iterations,
        target_win_rate=a.target_win_rate,
        idempotency_key=f"jobkavach-{s['dataset_id']}-{a.model}-{a.domain}-{a.general}",
    )
    if a.model:
        kw["model"] = a.model
    if a.domain:
        kw["augmentation_domain_rows"] = a.domain
    if a.general:
        kw["augmentation_general_rows"] = a.general
    run = c.autoscientist.create(**kw)
    print(dump(run))
    save_state(run_id=run.id, model=a.model, launched_at=time.strftime("%Y-%m-%d %H:%M:%S"))
    print(f"\nLaunched AutoScientist run {run.id}. Check with: python scripts/train_adaption.py status")


def cmd_status(c: Adaption, a) -> None:
    run = c.autoscientist.get(load_state()["run_id"])
    d = run.model_dump() if hasattr(run, "model_dump") else dict(run)
    keep = {k: d.get(k) for k in ["id", "status", "model", "training_method", "best_win_rate", "target_win_rate",
                                  "max_iterations", "current_iteration", "download_available", "error"] if k in d}
    print(json.dumps(keep or d, indent=2, default=str))
    if a.full:
        print(dump(run))


def cmd_download(c: Adaption, a) -> None:
    run_id = load_state()["run_id"]
    run = c.autoscientist.get(run_id)
    if not getattr(run, "download_available", False):
        sys.exit("Download not available yet: " + str(getattr(run, "status", "?")))
    out = ROOT / "release" / f"best-checkpoint-{run_id[:8]}.tgz"
    out.parent.mkdir(exist_ok=True)
    with c.autoscientist.with_streaming_response.download(run_id) as resp:
        resp.stream_to_file(out)
    print(f"Saved {out} ({out.stat().st_size / 1e6:.1f} MB). best_win_rate={getattr(run, 'best_win_rate', None)}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="processed", help="data folder: processed (v1) or processed_v2")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("models")
    u = sub.add_parser("upload"); u.add_argument("--name", default=None)
    for name in ["estimate", "launch"]:
        x = sub.add_parser(name)
        x.add_argument("--model", default=None, help="model id from `models`; omit to let AutoScientist choose")
        x.add_argument("--domain", type=int, default=12000, help="augmentation_domain_rows (0 = none)")
        x.add_argument("--general", type=int, default=5000, help="augmentation_general_rows (0 = none)")
        x.add_argument("--max-iterations", type=int, default=3)
        x.add_argument("--target-win-rate", type=float, default=0.8)
    st = sub.add_parser("status"); st.add_argument("--full", action="store_true")
    sub.add_parser("download")
    a = p.parse_args()
    set_data_dir(a.data)

    c = Adaption()  # reads ADAPTION_API_KEY
    {"models": cmd_models, "upload": cmd_upload, "estimate": cmd_estimate, "launch": cmd_launch,
     "status": cmd_status, "download": cmd_download}[a.cmd](c, a)


if __name__ == "__main__":
    main()
