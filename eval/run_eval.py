"""Generate JobKavach predictions on the held-out test set.

Backends
  hf      transformers (+ optional LoRA adapter). Use on Kaggle GPU or a local CUDA GPU.
  ollama  a model served by local Ollama (quick baseline, e.g. qwen3.5:4b).

Examples
  # base model, Kaggle / local GPU
  python eval/run_eval.py --backend hf --model Qwen/Qwen3.5-4B --name base
  # fine-tuned: base + adapter (local folder or Hugging Face repo)
  python eval/run_eval.py --backend hf --model Qwen/Qwen3.5-4B --adapter srujansrutha/jobkavach-qwen3.5-4b --name jobkavach
  # quick local baseline through Ollama
  python eval/run_eval.py --backend ollama --model qwen3.5:4b --name base_ollama

Thinking mode is turned off for Qwen3.5 so both models answer directly.

Writes eval/preds/<name>.jsonl  (id, output). Score with eval/score.py.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from jobkavach_common import parse_output  # noqa: E402

TEST = ROOT / "data" / "processed" / "test.jsonl"
PREDS = ROOT / "eval" / "preds"


def load_test(path: Path, limit: int | None) -> list[dict]:
    rows = [json.loads(l) for l in path.open(encoding="utf-8") if l.strip()]
    return rows[:limit] if limit else rows


def run_ollama(rows, model, host, out_f, done):
    import requests
    for i, r in enumerate(rows):
        if r["id"] in done:
            continue
        t = time.time()
        resp = requests.post(f"{host}/api/chat", json={
            "model": model, "stream": False,
            "messages": [{"role": "user", "content": r["prompt"]}],
            "think": False,
            # 4k context is plenty (prompts are < 1k tokens) and keeps the model fully on an 8 GB GPU
            "options": {"temperature": 0, "num_predict": 400, "num_ctx": 4096},
        }, timeout=300)
        text = resp.json()["message"]["content"]
        out_f.write(json.dumps({"id": r["id"], "output": text}, ensure_ascii=False) + "\n")
        out_f.flush()
        print(f"[{i + 1}/{len(rows)}] {time.time() - t:.1f}s valid={parse_output(text) is not None}")


def load_model(model_id, **kw):
    """Qwen3.5 is a vision-language model; try the multimodal classes first, then plain causal LM."""
    import transformers
    errors = []
    for cls in ["AutoModelForMultimodalLM", "AutoModelForImageTextToText", "AutoModelForCausalLM"]:
        if not hasattr(transformers, cls):
            continue
        try:
            return getattr(transformers, cls).from_pretrained(model_id, **kw)
        except Exception as e:  # wrong class for this architecture
            errors.append(f"{cls}: {e}")
    raise RuntimeError("Could not load model:\n" + "\n".join(errors))


def chat_text(tok, prompt):
    msgs = [{"role": "user", "content": prompt}]
    try:
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    except TypeError:
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)


def run_hf(rows, model_id, adapter, batch_size, out_f, done, load_4bit):
    import torch
    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(model_id)
    tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    kw = {"device_map": "auto"}
    if load_4bit:
        from transformers import BitsAndBytesConfig
        kw["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.float16)
    else:
        kw["torch_dtype"] = torch.float16
    model = load_model(model_id, **kw)
    if adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, adapter)
    model.eval()

    todo = [r for r in rows if r["id"] not in done]
    for s in range(0, len(todo), batch_size):
        batch = todo[s:s + batch_size]
        texts = [chat_text(tok, r["prompt"]) for r in batch]
        enc = tok(texts, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
        t = time.time()
        with torch.no_grad():
            gen = model.generate(**enc, max_new_tokens=400, do_sample=False, pad_token_id=tok.pad_token_id)
        outs = tok.batch_decode(gen[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)
        for r, o in zip(batch, outs):
            out_f.write(json.dumps({"id": r["id"], "output": o}, ensure_ascii=False) + "\n")
        out_f.flush()
        valid = sum(parse_output(o) is not None for o in outs)
        print(f"[{min(s + batch_size, len(todo))}/{len(todo)}] {time.time() - t:.1f}s valid={valid}/{len(outs)}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--backend", choices=["hf", "ollama"], required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--adapter", default=None, help="LoRA adapter folder or HF repo (hf backend)")
    p.add_argument("--name", required=True, help="output name -> eval/preds/<name>.jsonl")
    p.add_argument("--test", default=str(TEST))
    p.add_argument("--limit", type=int, default=None)
    p.add_argument("--batch-size", type=int, default=8)
    p.add_argument("--load-4bit", action="store_true")
    p.add_argument("--ollama-host", default="http://localhost:11434")
    a = p.parse_args()

    rows = load_test(Path(a.test), a.limit)
    PREDS.mkdir(parents=True, exist_ok=True)
    out = PREDS / f"{a.name}.jsonl"
    done = set()
    if out.exists():  # resume
        done = {json.loads(l)["id"] for l in out.open(encoding="utf-8") if l.strip()}
        print(f"Resuming: {len(done)} rows already done")
    with out.open("a", encoding="utf-8") as f:
        if a.backend == "ollama":
            run_ollama(rows, a.model, a.ollama_host, f, done)
        else:
            run_hf(rows, a.model, a.adapter, a.batch_size, f, done, a.load_4bit)
    print("Wrote", out)


if __name__ == "__main__":
    main()
