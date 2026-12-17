# HackCulture form: copy-paste answers

**Project Title**
JobKavach: a 4B on-device model that catches Indian job and task scams

**Briefly describe your idea**
India's job seekers face a wave of fee-based "interview calls", Telegram task scams, fake offer letters, Aadhaar/OTP theft and overseas visa rackets, usually on WhatsApp, Telegram and SMS, often in Hinglish. JobKavach is Qwen3.5-4B fine-tuned with Adaption AutoScientist (LoRA, with Adaptive Data augmentation) on a new open dataset of 6,420 real EMSCAD postings and India-specific messages, including hard negatives like official exam fees and walk-in drives. It returns JSON with a verdict (scam/suspicious/legit), a risk score, one of 12 scam types, the red flags it found and advice (including the 1930 helpline). On a 448-message held-out benchmark (unseen templates, real postings and hand-written messages; fp16 on Kaggle), verdict accuracy rose from 66.5% to 89.3%, macro-F1 from 60.3% to 87.1%, scam-type accuracy from 40.8% to 72.8%, and genuine jobs wrongly flagged fell from 39.5% to 7.1%. Analysing the augmented training set (Adaption Visualize plus my own verification script) showed that 73% of the augmentation rows were off-task, which explains why the LLM-judged win rate (40.4%) understates the benchmark gain. Weights, data, benchmark notebook and code are all open.

**Project GitHub repository**
https://github.com/srujansrutha/JobKavach

**Kaggle Link**
https://www.kaggle.com/datasets/jsrujanvishwakarma/jobkavach-india-job-scams

**Hugging Face Link**
https://huggingface.co/srujansrutha/jobkavach-qwen3.5-4b

**Additional URL**
https://www.kaggle.com/code/jsrujanvishwakarma/jobkavach-eval (benchmark notebook: base vs fine-tuned, reproducible)
Also: https://huggingface.co/datasets/srujansrutha/jobkavach-india-job-scams

**Social Media post link (LinkedIn)**
https://www.linkedin.com/posts/srujan-vishwakarma_ai-machinelearning-llm-share-7539346433112670208-Eg51/
**Social Media post link (X)**: paste after posting

---

# LinkedIn post (side-project / hackathon framing)

Side project: I built and open-sourced JobKavach 🛡️, a small 4B AI model that spots Indian job scams before people pay.

Most of us have seen messages like these on WhatsApp, Telegram or SMS:
"Pay ₹1,499 registration to confirm your interview."
"Like YouTube videos, earn ₹5,000 a day. Join our Telegram."
"Congratulations, you're selected at <big brand>. Pay for your laptop insurance."

I built JobKavach for the Adaptive Intelligence Challenge, an open-source model-building hackathon by Adaption and HackCulture.

What it does: paste any job-related message (English or Hinglish) and it returns a verdict (scam / suspicious / legit), a risk score, the scam type, the exact red flags and what to do next.

How I built it:
→ A new open dataset: 6,420 examples from real job postings plus India-specific scam patterns (task scams, fake offer letters, Aadhaar/OTP theft, overseas visa rackets, money-mule "payment agent" jobs), including tricky genuine cases like government exam fees and walk-in drives.
→ Fine-tuned Qwen3.5 4B with Adaption's AutoScientist, which co-optimises the data and the training recipe.
→ Benchmarked on 448 held-out messages the model never saw in training.

Results vs the base model:
✅ Verdict accuracy: 66.5% → 89.3%
✅ Genuine messages wrongly flagged: 39.5% → 7.1%
✅ Scam type identified: 40.8% → 72.8%
✅ Real job-board postings judged correctly: 51.3% → 87.3%

It's small enough to run on a laptop GPU, and everything is open source:
🤗 Model: https://huggingface.co/srujansrutha/jobkavach-qwen3.5-4b
📊 Dataset: https://www.kaggle.com/datasets/jsrujanvishwakarma/jobkavach-india-job-scams
📓 Benchmark notebook: https://www.kaggle.com/code/jsrujanvishwakarma/jobkavach-eval
💻 Code: https://github.com/srujansrutha/JobKavach

If you or someone you know has lost money to a job scam in India, report it on 1930 or cybercrime.gov.in.

Thanks to Adaption and HackCulture for the credits and the challenge.

#AI #MachineLearning #LLM #FineTuning #OpenSource #Hackathon #India #CyberSafety #Adaption

---

# X post (277 / 280 characters)

JobKavach 🛡️: a 4B model that flags Indian job scams (fee "interviews", Telegram task groups, fake offers) in English + Hinglish.

Tuned Qwen3.5 4B with @adaption_ai AutoScientist: accuracy 66.5%→89.3%, false alarms on real jobs 39.5%→7.1%.

Weights 👇 https://huggingface.co/srujansrutha/jobkavach-qwen3.5-4b
