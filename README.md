# JobKavach 🛡️: a 4B on-device model that catches Indian job and task scams

> *Kavach* (कवच) means "armour". JobKavach gives job seekers a second opinion before they pay a "registration fee", join a "task group" or share an OTP.

**Model:** [srujansrutha/jobkavach-qwen3.5-4b](https://huggingface.co/srujansrutha/jobkavach-qwen3.5-4b) · **Dataset:** [Kaggle](https://www.kaggle.com/datasets/jsrujanvishwakarma/jobkavach-india-job-scams) · **Benchmark notebook:** [Kaggle](https://www.kaggle.com/code/jsrujanvishwakarma/jobkavach-eval) · Built for the Adaption **Adaptive Intelligence Challenge**.

## The problem

Job seekers in India are targeted every day by fee-based "interview calls", Telegram task scams ("like videos, rate hotels, then recharge to withdraw"), fake offer letters impersonating big brands, overseas visa rackets and money-mule "payment agent" jobs. These arrive on WhatsApp, Telegram, SMS and email, often in Hinglish. General chat models either miss them or flag every recruiter message.

## What JobKavach does

Paste any job message or posting. JobKavach replies with JSON:

```json
{
  "verdict": "scam",
  "risk_score": 95,
  "scam_type": "task_scam",
  "red_flags": [
    "Pay-per-task work (likes, reviews, ratings, follows)",
    "Pay is far above normal for the effort or role",
    "Moves the conversation to a Telegram group or chat"
  ],
  "advice": "This is a task scam. Leave the group and report it at cybercrime.gov.in or 1930."
}
```

- **3 verdicts:** `scam`, `suspicious`, `legit`
- **12 scam types:** upfront fee, task scam, fake offer letter, data-entry WFH, identity theft (Aadhaar/PAN/OTP), overseas job, money mule, fake placement agency, government-job scam, MLM recruitment, fraudulent posting, none
- **Small enough for a laptop GPU or phone** (4B parameters, LoRA adapter)

## Results (held-out test set, 448 messages, never used in training)

RESULTS_TABLE

- **scam_caught_%**: real scams where the model warned the user (`scam` or `suspicious`)
- **legit_false_alarm_%**: genuine jobs wrongly called a `scam`
- Adaption AutoScientist win rate vs base model: **WIN_RATE**

Reproduce: [`notebooks/jobkavach_eval.ipynb`](notebooks/jobkavach_eval.ipynb), or locally with `eval/run_eval.py` and `eval/score.py`.

## Dataset

| Source | Train | Test | What it is |
|---|---|---|---|
| EMSCAD (CC0) | 2,490 | 150 | Real job postings labelled fraudulent / genuine, de-duplicated, with legit "hard negatives" (no company profile or logo) |
| Synthetic India | 3,930 | 266 | WhatsApp / Telegram / SMS / email / LinkedIn messages in English and Hinglish across 27 archetypes (10 scam, 5 suspicious, 12 legit) |
| Curated | – | 32 | Hand-written, hand-checked messages in styles different from the templates |

**No leakage by design:** the synthetic test set uses only templates that are never used for training, EMSCAD duplicates are removed before splitting, and the build script asserts that no test message appears in the training data.

**Hard negatives:** real government exam notices with official application fees, walk-in drives asking you to bring an ID, paid trial tasks, staffing agencies and referrals. These keep the model from flagging every message that mentions money or documents.

Brand names appear in **both** scam (impersonation) and legit messages so the model cannot learn "brand name = scam". All people, phone numbers (masked), UPI IDs and email handles in the synthetic data are randomly generated.

## Training

1. `scripts/build_dataset.py` builds `train.csv` (prompt/completion) and `test.jsonl`
2. `scripts/train_adaption.py upload` uploads to Adaption
3. `scripts/train_adaption.py launch --model <Qwen/Qwen3.5-4B>` runs **AutoScientist** (SFT, LoRA), which co-optimises data augmentation and the training recipe against the base model
4. Export to Hugging Face and Kaggle from the Adaption platform

## Run it

```bash
pip install -r requirements.txt
python scripts/build_dataset.py
python eval/run_eval.py --backend hf --model Qwen/Qwen3.5-4B --adapter srujansrutha/jobkavach-qwen3.5-4b --name jobkavach
python eval/score.py jobkavach
```

## Limitations and responsible use

- JobKavach gives a second opinion, not a guarantee. Always verify employers through official websites.
- The synthetic portion is template-generated, so real scams with very new scripts may be missed. The curated and EMSCAD test sets measure this.
- It is not trained to judge whether a company is real. It looks for warning signs in the message itself.
- If you've lost money, report it immediately on **1930** (National Cyber Crime Helpline) or **cybercrime.gov.in**.

## Repo layout

```
scripts/jobkavach_common.py   prompt, label schema, output parser (shared by train/eval)
scripts/synthetic_india.py    India-specific message templates (last template per archetype = test only)
scripts/build_dataset.py      builds train/test from EMSCAD + synthetic + curated
scripts/train_adaption.py     Adaption upload / launch / status / download
data/curated_test.jsonl       hand-written test messages
eval/run_eval.py, score.py    benchmark harness
notebooks/jobkavach_eval.ipynb  Kaggle notebook: base vs fine-tuned
```

Author: J Srujan Vishwakarma · [LinkedIn](https://linkedin.com/in/srujan-vishwakarma)
