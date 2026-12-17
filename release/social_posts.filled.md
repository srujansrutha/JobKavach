# LinkedIn post (fill in the numbers once eval is done)

I built and open-sourced JobKavach 🛡️, a small 4B AI model that spots Indian job scams before job seekers pay.

Every job seeker I know has received one of these:
"Pay ₹1,499 registration to confirm your interview."
"Like YouTube videos, earn ₹5,000 a day. Join our Telegram."
"Congratulations, you're selected at <big brand>. Pay for your laptop insurance."

So for the Adaptive Intelligence Challenge by Adaption, I trained a model for exactly this.

What it does: paste any WhatsApp, Telegram, SMS, email or LinkedIn job message (English or Hinglish). It returns a verdict (scam / suspicious / legit), a risk score, the scam type, the exact red flags and what to do next.

How I built it:
→ A new open dataset: 6,420 training examples from real EMSCAD postings plus India-specific scam patterns (task scams, fake offer letters, Aadhaar/OTP theft, overseas visa rackets, money-mule "payment agent" jobs). It also includes hard negatives like real government exam fees and walk-in drives.
→ Fine-tuned Qwen3.5 4B with Adaption's AutoScientist, which co-optimises the data and the training recipe.
→ Benchmarked on a 448-message held-out set, using templates the model never saw in training.

Results vs the base model:
✅ Scams caught: 90.2% → 92.9%
✅ Verdict accuracy: 66.5% → 89.3%
✅ Scam type identified: 40.8% → 72.8%
Genuine jobs wrongly flagged: 39.5% → 7.1%

It's small enough to run on a laptop GPU, and everything is open:
🤗 Model: https://huggingface.co/srujansrutha/jobkavach-qwen3.5-4b
📊 Dataset + benchmark: https://www.kaggle.com/datasets/jsrujanvishwakarma/jobkavach-india-job-scams
💻 Code: https://github.com/srujansrutha/JobKavach

If you've lost money to a job scam in India, report it on 1930 or cybercrime.gov.in.

Thanks to @Adaption and HackCulture for the credits and the challenge.

#AI #MachineLearning #LLM #FineTuning #OpenSource #India #CyberSafety #JobSearch #Adaption #AdaptiveIntelligenceChallenge

---

# X post (280 characters)

Built JobKavach 🛡️: a 4B model that flags Indian job & task scams (fee "interviews", Telegram task groups, fake offer letters) in English + Hinglish.

Fine-tuned Qwen3.5 4B with @adaption_ai AutoScientist. Scams caught: 90.2% → 92.9%.

Open weights + data 👇 https://huggingface.co/srujansrutha/jobkavach-qwen3.5-4b
