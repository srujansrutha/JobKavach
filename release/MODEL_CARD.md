---
license: apache-2.0
base_model: Qwen/Qwen3.5-4B
language:
- en
- hi
tags:
- scam-detection
- fraud-detection
- job-scams
- india
- hinglish
- lora
- adaption
- autoscientist
datasets:
- jsrujanvishwakarma/jobkavach-india-job-scams
pipeline_tag: text-generation
---

# JobKavach 4B: Indian job and task scam detector

**JobKavach** (*kavach* = armour) is **Qwen3.5 4B** fine-tuned with **Adaption AutoScientist** (SFT, LoRA) to check job messages that Indian job seekers receive on WhatsApp, Telegram, SMS, email, LinkedIn and job portals, in English and Hinglish.

It returns a JSON object with a **verdict** (`scam` / `suspicious` / `legit`), a **risk score**, one of **12 scam types**, the specific **red flags** it found and **advice** (including India's 1930 cyber-fraud helpline).

## Results on a held-out test set (448 messages, never trained on)

RESULTS_TABLE

Both models: same prompt, greedy decoding, thinking off, fp16 on a Kaggle T4. "Genuine jobs flagged" counts real jobs that got any warning (`scam` or `suspicious`).

Adaption AutoScientist win rate vs the base model: **WIN_RATE**. This is an LLM-judged pairwise score on held-out rows of the training data. JobKavach's answers are short and structured by design, and the judge often prefers the base model's longer explanations, so the held-out benchmark above is the main result.

## Training

Adaption **AutoScientist**, SFT with LoRA (r=64, alpha=128, all attention and MLP projections, 3 epochs, cosine LR) on Qwen3.5-4B. Adaptive Data added 12,000 domain and 5,000 general augmentation rows. AutoScientist ran 3 iterations and released the best checkpoint.
The test set mixes real EMSCAD postings, synthetic India messages from **templates never used in training**, and 32 hand-written messages. Reproduce with the [benchmark notebook](https://www.kaggle.com/code/jsrujanvishwakarma/jobkavach-eval).

## How to use

```python
import json, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

BASE, ADAPTER = "Qwen/Qwen3.5-4B", "srujansrutha/jobkavach-qwen3.5-4b"
tok = AutoTokenizer.from_pretrained(BASE)
model = AutoModelForCausalLM.from_pretrained(BASE, torch_dtype=torch.float16, device_map="auto")
model = PeftModel.from_pretrained(model, ADAPTER)

PROMPT = open("prompt_template.txt").read()  # same template as training, see GitHub repo
msg = "Part time job! Earn Rs 5000 daily by rating hotels on Google Maps. Join Telegram: [link]"
text = tok.apply_chat_template([{"role": "user", "content": PROMPT.format(channel="WhatsApp", message=msg)}],
                               tokenize=False, add_generation_prompt=True)
ids = tok(text, return_tensors="pt", add_special_tokens=False).to(model.device)
out = model.generate(**ids, max_new_tokens=400, do_sample=False)
print(tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True))
```

The exact prompt template is in `scripts/jobkavach_common.py` in the [GitHub repo](https://github.com/srujansrutha/JobKavach). Use it unchanged for best results.

## Training data

6,420 prompt/completion pairs: 2,490 real postings from EMSCAD (CC0) and 3,930 synthetic India-specific messages across 27 archetypes (10 scam, 5 suspicious, 12 legit, including hard negatives such as official government-exam fees, walk-in drives and paid trial tasks). AutoScientist added domain and general augmentation rows before training. Full details are on the [dataset card](https://www.kaggle.com/datasets/jsrujanvishwakarma/jobkavach-india-job-scams).

## Intended use and limitations

- **Intended use:** a second opinion for job seekers, and a building block for helplines, placement cells and job boards.
- It looks for warning signs in the message. It does **not** verify whether a company or person is real.
- Synthetic training messages come from templates, so brand-new scam scripts may be missed. Treat `legit` as "no warning signs found", not as proof of safety.
- Do not use it to make automated decisions about people. Keep a human in the loop.
- If money has been lost, call **1930** or report at **cybercrime.gov.in**.

## Licence

Base model: Qwen3.5 4B, Apache-2.0. Adapter and dataset released for research and public-good use.
