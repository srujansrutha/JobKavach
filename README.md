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

| Metric (%) | Qwen3.5 4B base | **JobKavach 4B** | Change |
|---|---|---|---|
| Verdict accuracy | 66.5 | **89.3** | +22.8 |
| Macro-F1 | 60.3 | **87.1** | +26.8 |
| Scams caught | 90.2 | **92.9** | +2.7 |
| Genuine jobs flagged (scam or suspicious) ↓ | 39.5 | **7.1** | -32.4 |
| Genuine jobs called scam ↓ | **1.9** | 4.3 | +2.4 |
| Scam type correct | 40.8 | **72.8** | +32.0 |
| Valid JSON | 100.0 | 100.0 | 0.0 |

Verdict accuracy by test slice (%):

| Slice | Base | JobKavach |
|---|---|---|
| Hand-written | **81.2** | 78.1 |
| Real postings (EMSCAD) | 51.3 | **87.3** |
| India messages, unseen templates | 73.3 | **91.7** |

- **Scams caught**: real scams where the model warned the user (`scam` or `suspicious`).
- **Genuine jobs flagged**: real jobs that got any warning. The base model warns on 2 in 5 genuine jobs, so its warnings are easy to ignore; JobKavach cuts that to about 1 in 14.
- Both models: same prompt, greedy decoding, thinking off, fp16 on a Kaggle T4.
- Adaption AutoScientist win rate vs base model (LLM-judged, on held-out rows of the training data): **40.4% (AutoScientist run `ca5d811d`)**. JobKavach's answers are deliberately short and structured; the judge often prefers the base model's longer explanations even when the base verdict is wrong. That's why I report accuracy on a separate held-out benchmark as the main result.
- The hand-written slice is only 32 messages, so one message is about 3 points.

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
3. `scripts/train_adaption.py launch --model Qwen/Qwen3.5-4B --domain 12000 --general 5000 --max-iterations 3` runs **AutoScientist** (SFT, LoRA), which co-optimises data augmentation and the training recipe against the base model
4. `scripts/train_adaption.py download` fetches the best checkpoint

AutoScientist's chosen recipe for the released model: LoRA r=64, alpha=128, all attention and MLP projections, 3 epochs, cosine schedule, plus 12,000 domain and 5,000 general augmentation rows generated by Adaptive Data. Training loss fell from 1.25 to about 0.58.

### What AutoScientist actually trained on (Visualize + verification)

I explored the augmented training set (dataset `75dfc4be`, 23,420 rows) with Adaption's **Visualize** chat. Its reported counts did not match the data (for example 5,071 scam rows), so I downloaded the dataset through the API and counted it myself with `eval/augmented_stats.py`:

| Row source | Rows | Rows in the JobKavach JSON task format |
|---|---|---|
| original (my dataset) | 6,420 | 6,420 |
| domain-specific augmentation (career-workplace, legal, corporate, finance, tech) | 12,000 | 0 |
| domain-diversity augmentation (general chat) | 5,000 | 0 |

Real counts in the original rows: 2,490 scam, 3,380 legit, 550 suspicious. **73% of the augmented training data was outside the scam-checking task** (for example, analysing a Canadian tenancy tribunal case). That helps explain why the LLM-judged win rate (40.4%), which is computed on held-out rows of this mixed dataset, understates the gain on the scam benchmark (verdict accuracy 66.5% → 89.3%). Next step: rerun AutoScientist with only similar-row augmentation, so the extra data stays on-task.

### Ablation: message-specific explanations (v2)

The AutoScientist judge seemed to prefer longer, message-specific explanations, so I built a v2 dataset with the **same messages, labels and split**, where every red flag and piece of advice quotes the message itself (for example *"Asks you to pay ₹2,349 as a 'processing fee' before you are hired"*; 96.5% of flags became specific). Trained with the same AutoScientist settings, it reached a best win rate of **40.2%** vs **40.4%** for v1, so no gain. I released the v1 model. The v2 builder is in `scripts/specifics.py` (`python scripts/build_dataset.py --v2`).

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
