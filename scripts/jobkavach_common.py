"""Shared prompt, label schema and output parser for JobKavach.

Training data, evaluation and the demo all import from here, so the model is
always asked the same question in the same format.
"""
from __future__ import annotations

import json
import re

VERDICTS = ["scam", "suspicious", "legit"]

SCAM_TYPES = [
    "none",
    "upfront_fee",
    "task_scam",
    "fake_offer_letter",
    "data_entry_wfh",
    "identity_theft",
    "overseas_job",
    "money_mule",
    "fake_placement_agency",
    "govt_job_scam",
    "mlm_recruitment",
    "fraudulent_posting",
]

# Canonical red-flag phrases. Keeping one wording per flag makes the
# training targets consistent and the outputs easy to aggregate.
RED_FLAGS = {
    "upfront_fee": "Asks for money upfront (registration, training, deposit or kit fee)",
    "unrealistic_pay": "Pay is far above normal for the effort or role",
    "no_interview": "Selection or offer without a proper interview or exam",
    "personal_contact": "Recruiter uses a personal phone, WhatsApp or UPI ID instead of official channels",
    "personal_email": "Uses a free email address (Gmail/Yahoo) instead of a company domain",
    "urgency": "Pressure to act fast (limited slots, short deadline)",
    "asks_id_docs": "Asks for Aadhaar, PAN or other ID documents too early",
    "asks_otp": "Asks you to share an OTP",
    "asks_bank": "Asks for bank account, net banking or card details",
    "task_based": "Pay-per-task work (likes, reviews, ratings, follows)",
    "prepaid_tasks": "Asks you to recharge or deposit money to unlock higher earnings",
    "moves_to_telegram": "Moves the conversation to a Telegram group or chat",
    "moves_to_whatsapp": "Moves hiring to WhatsApp-only chat",
    "impersonation": "Claims to be a well-known company but contacts you unofficially",
    "no_skills": "Says no skills or experience are needed for high pay",
    "easy_wfh": "Easy work-from-home job (typing, copy-paste, form filling)",
    "guaranteed": "Guarantees a job, visa or selection",
    "money_handling": "Asks you to receive or move money through your account or wallet",
    "recruit_others": "Income depends on recruiting other people",
    "penalty_threat": "Threatens penalties or legal action",
    "remote_app": "Asks you to install an unknown app or share screen/login",
    "fake_link": "Asks you to pay or register through an unofficial link",
    "secrecy": "Asks you to keep the offer secret",
    "no_company_details": "Little or no verifiable information about the company",
    "unpaid_work": "Asks for a large amount of unpaid work before any interview",
    "crypto_pay": "Salary paid only in cryptocurrency",
    "vague_requirements": "Vague role or requirements",
    "direct_contact": "Posting asks you to contact a personal email or phone directly",
}

PROMPT_TEMPLATE = (
    "You are JobKavach, a job-scam checker for job seekers in India.\n"
    "Read the job message below and reply with only a JSON object with these keys:\n"
    '"verdict": "scam", "suspicious" or "legit"\n'
    '"risk_score": integer from 0 (safe) to 100 (certain scam)\n'
    '"scam_type": one of ' + ", ".join(SCAM_TYPES) + "\n"
    '"red_flags": list of short warning signs found in the message (empty list if none)\n'
    '"advice": one or two sentences telling the job seeker what to do\n\n'
    "Channel: {channel}\n"
    "Message:\n"
    '"""\n{message}\n"""'
)


def build_prompt(message: str, channel: str) -> str:
    return PROMPT_TEMPLATE.format(message=message.strip(), channel=channel)


def build_completion(verdict: str, risk_score: int, scam_type: str,
                     red_flags: list[str], advice: str) -> str:
    assert verdict in VERDICTS, verdict
    assert scam_type in SCAM_TYPES, scam_type
    return json.dumps(
        {
            "verdict": verdict,
            "risk_score": int(risk_score),
            "scam_type": scam_type,
            "red_flags": red_flags,
            "advice": advice,
        },
        ensure_ascii=False,
    )


_JSON_RE = re.compile(r"\{.*\}", re.S)


def parse_output(text: str) -> dict | None:
    """Return the model's JSON as a dict, or None if it is not valid.

    Accepts a JSON object wrapped in code fences or surrounded by prose,
    since base models often add those.
    """
    if text is None:
        return None
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)  # Qwen thinking block, if any
    text = text.strip()
    text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.M).strip()
    candidates = [text]
    m = _JSON_RE.search(text)
    if m:
        candidates.append(m.group(0))
    for c in candidates:
        try:
            obj = json.loads(c)
            if isinstance(obj, dict):
                return obj
        except Exception:
            continue
    return None


def normalise_verdict(obj: dict | None) -> str | None:
    if not obj:
        return None
    v = str(obj.get("verdict", "")).strip().lower()
    if v in VERDICTS:
        return v
    if v in {"fraud", "fake", "fraudulent", "scam alert"}:
        return "scam"
    if v in {"legitimate", "genuine", "safe", "real"}:
        return "legit"
    if v in {"unclear", "caution", "uncertain", "possibly scam"}:
        return "suspicious"
    return None
