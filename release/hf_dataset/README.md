---
license: cc-by-4.0
language:
- en
- hi
task_categories:
- text-classification
- text-generation
tags:
- scam-detection
- fraud
- job-scams
- india
- hinglish
- instruction-tuning
size_categories:
- 1K<n<10K
configs:
- config_name: default
  data_files:
  - split: train
    path: train.csv
  - split: test
    path: test.jsonl
---
# JobKavach: India Job & Task Scam Dataset (v1)

**Model:** [srujansrutha/jobkavach-qwen3.5-4b](https://huggingface.co/srujansrutha/jobkavach-qwen3.5-4b) · **Code:** [github.com/srujansrutha/JobKavach](https://github.com/srujansrutha/JobKavach) · **Kaggle:** [jsrujanvishwakarma/jobkavach-india-job-scams](https://www.kaggle.com/datasets/jsrujanvishwakarma/jobkavach-india-job-scams)

An instruction-tuning and benchmark dataset for detecting job scams aimed at Indian job seekers. It covers WhatsApp, Telegram, SMS, email, LinkedIn, Instagram and job-portal messages in English and Hinglish.

## Files

| File | Rows | Use |
|---|---|---|
| `train.csv` | 6,420 | `prompt`, `completion` (JSON label) + `source`, `archetype`, `verdict`, `scam_type` |
| `train_raw.jsonl` | 6,420 | Raw `message`, `channel` and label fields (no prompt wrapper) |
| `test.jsonl` | 448 | Held-out benchmark with gold labels. **Do not train on it.** |

## Label schema

```json
{"verdict": "scam | suspicious | legit",
 "risk_score": 0-100,
 "scam_type": "none | upfront_fee | task_scam | fake_offer_letter | data_entry_wfh | identity_theft | overseas_job | money_mule | fake_placement_agency | govt_job_scam | mlm_recruitment | fraudulent_posting",
 "red_flags": ["..."],
 "advice": "..."}
```

Red flags use a fixed vocabulary of 28 phrases (for example, "Asks for money upfront (registration, training, deposit or kit fee)" or "Asks you to share an OTP").

## Composition

| Source | Train | Test | Notes |
|---|---|---|---|
| EMSCAD | 2,490 (790 fraud / 1,700 legit) | 150 (50 / 100) | Real postings, CC0. HTML-unescaped, de-duplicated, anonymised tokens kept as [link] / [email] / [phone]. 700 legit hard negatives without a company profile or logo. Red flags for fraudulent posts come from transparent keyword rules. |
| Synthetic India | 3,930 | 266 | 27 archetypes. The test split uses only the **last template of each archetype, which is never used in training**. |
| Curated | – | 32 | Hand-written in different styles; checked by the author |

Verdicts (train): scam 2,490 · legit 3,380 · suspicious 550.

## How the synthetic data was made

Template generator (`scripts/synthetic_india.py`) with randomised names, companies, roles, cities, amounts, channels, casing and emoji.
- Well-known brand names appear in **both** scam (impersonation) and legit messages, so brand names alone don't decide the label.
- Phone numbers are masked (`+91 9XXXXX1234`). UPI IDs and email handles are random strings, not real accounts.
- About 30% of the templates are in Hinglish.

## Limitations

- The synthetic text is template-based and less varied than real scams, so the EMSCAD and curated test slices matter most.
- EMSCAD is mostly US-based postings from 2012–2014.
- Labels are for message-level warning signs, not company verification.

## Licence and citation

EMSCAD portion: CC0 (Vidros et al., 2017, *Automatic Detection of Online Recruitment Frauds*). Synthetic and curated portions: CC BY 4.0, by J Srujan Vishwakarma.
