"""v2 targets: message-specific red flags and advice.

v1 used one fixed phrase per red flag ("Asks for money upfront ..."). An LLM judge
prefers answers that point at the evidence in the message, e.g.
"Asks you to pay ₹2,349 as a 'processing fee' before any interview".

Everything here is deterministic (no RNG), so the v1 and v2 datasets contain exactly
the same messages, labels and train/test split; only the explanation text changes.
"""
from __future__ import annotations

import re

from jobkavach_common import RED_FLAGS

FEE_WORDS = (r"(registration|processing|training|joining|security|verification|insurance|work permit|visa|"
             r"medical|kit|deposit|recharge|starter pack|activation|form|uniform|bond|document|laptop|"
             r"certificate|reservation|equipment)")
FEE_RE = re.compile(FEE_WORDS + r"[\w\s&/+-]{0,30}?(fee|charges?|amount|kit|pack|cost)", re.I)
TASK_RE = re.compile(r"(like YouTube videos|follow Instagram pages|5 star rating|rating dena|boost product ratings|"
                     r"rate \w+ hotels|VIP merchant tasks|form filling|copy paste|captcha typing|typing)", re.I)
DOC_TERMS = ["Aadhaar", "PAN", "cancelled cheque", "bank passbook", "selfie", "bank statement", "date of birth",
             "marksheets", "OTP"]
BANK_TERMS = ["net banking details", "bank account number", "IFSC", "bank statement", "bank passbook",
              "bank account", "wallet", "login"]
GUARANTEE_RE = re.compile(r"(100% (visa|job) guarantee|selection guaranteed|guaranteed|visa pakka|job pakki|"
                          r"Interview Assurance|PR pathway)", re.I)
URGENCY_RE = re.compile(r"(within \d+ (hours?|hrs|days?|min)|before \d+ hours|within 24 hours|before (today|tonight|tomorrow)[\w ]*|"
                        r"by (today|tonight|tomorrow)[\w ]*|only \d+ slots left|limited (seats|slots)|seats limited|"
                        r"aaj hi|kal se list band|jaldi karo|immediately|URGENT|walk in [\w ]*today|"
                        r"10 min mein|start today|instant joining)", re.I)


def _in(val: str, msg: str) -> bool:
    return str(val).lower() in msg.lower()


def _money(msg: str, s: dict, keys=("visa_fee", "fee_big", "fee2", "fee"), fallback: bool = True) -> str | None:
    for k in keys:
        if s and s.get(k) and _in(s[k], msg):
            return "₹" + s[k]
    if not fallback:
        return None
    m = re.search(r"(₹|Rs\.? ?)\s?([\d,]{3,})", msg)
    return ("₹" + m.group(2)) if m else None


def _fee_purpose(msg: str) -> str | None:
    m = FEE_RE.search(msg)
    if not m:
        return None
    phrase = re.sub(r"\s+", " ", m.group(0)).strip(" .,")
    return phrase.lower() if len(phrase) <= 45 else None


def _find(terms, msg):
    low = msg.lower()
    return [t for t in terms if t.lower() in low]


def _join(items):
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def _company(msg: str, s: dict) -> str | None:
    for k in ("brand", "company", "fictional"):
        if s and s.get(k) and _in(s[k], msg):
            return s[k]
    return None


def flag_text(key: str, msg: str, s: dict | None) -> str:
    """Specific red-flag sentence for `key`, falling back to the canonical v1 phrase."""
    s = s or {}
    amt = _money(msg, s)
    company = _company(msg, s)
    if key == "upfront_fee" and amt:
        purpose = _fee_purpose(msg)
        return (f"Asks you to pay {amt} as a '{purpose}' before you are hired" if purpose
                else f"Asks you to pay {amt} before you are hired")
    if key == "prepaid_tasks":
        return f"Asks you to recharge {amt or 'money'} to unlock 'higher commission' tasks before you can withdraw"
    if key == "unrealistic_pay":
        for k, fmt in [("task_pay", "Pays ₹{} per task for trivial online clicks"),
                       ("pay_day", "Promises ₹{} a day for simple, unskilled work"),
                       ("pay_week", "Promises ₹{} a week for a part-time 'agent' role"),
                       ("ctc_high", "Offers {} LPA, far above normal for this role and with no real selection"),
                       ("pay_month", "Promises ₹{}/month for work that needs no skills or interview"),
                       ("fee2", "Pays ₹{} per account, which only makes sense for fraud")]:
            if s.get(k) and _in(s[k], msg):
                return fmt.format(s[k])
    if key == "personal_contact":
        if s.get("upi") and _in(s["upi"], msg):
            return f"Asks for payment to a personal UPI ID ({s['upi']}) instead of a company account"
        if s.get("phone") and _in(s["phone"], msg):
            return f"Uses a personal mobile number ({s['phone']}) instead of an official HR channel"
        if "whatsapp" in msg.lower():
            return "Moves you to a personal WhatsApp number instead of an official HR channel"
    if key == "personal_email" and s.get("gmail") and _in(s["gmail"], msg):
        dom = s["gmail"].split("@")[1]
        who = f"'{company}' HR" if company else "The 'HR team'"
        return f"{who} writes from a free {dom} address ({s['gmail']}), not a company domain"
    if key == "urgency":
        m = URGENCY_RE.search(msg)
        if m:
            return f"Pressures you to act fast ('{m.group(0).strip()}')"
    if key == "asks_id_docs":
        docs = [d for d in _find(DOC_TERMS, msg) if d != "OTP"]
        if docs:
            return f"Asks for your {_join(docs)} before any verified offer"
    if key == "asks_otp":
        return "Asks you to share an OTP sent to your phone; no employer ever needs this"
    if key == "asks_bank":
        terms = _find(BANK_TERMS, msg)
        if terms:
            return f"Asks for your {_join(terms[:2])}, which a recruiter never needs"
    if key == "task_based":
        m = TASK_RE.search(msg)
        if m:
            return f"Pay-per-task work ('{m.group(0)}'), a known task-scam pattern"
    if key == "moves_to_telegram":
        return "Pushes you into a Telegram group or chat instead of a formal hiring process"
    if key == "moves_to_whatsapp":
        return "Keeps the whole 'hiring' on WhatsApp with no official email or interview"
    if key == "impersonation" and company:
        return f"Uses {company}'s name but contacts you through unofficial channels"
    if key == "no_interview":
        if re.search(r"no exam|koi exam nahi|bina interview|not required|no interview|directly selected|"
                     r"direct(ly)? select", msg, re.I):
            return "Claims you are selected without any interview or exam"
        return "Moves straight to an offer or payment without a proper interview"
    if key == "easy_wfh":
        m = TASK_RE.search(msg) or re.search(r"data entry|typing|copy paste|form filling", msg, re.I)
        if m:
            return f"Easy '{m.group(0)}' work-from-home job with outsized pay"
    if key == "guaranteed":
        m = GUARANTEE_RE.search(msg)
        if m:
            return f"Guarantees the outcome ('{m.group(0)}'), which no genuine recruiter can"
    if key == "money_handling":
        if re.search(r"crypto|usdt|wallet", msg, re.I):
            return "Asks you to move money or crypto through your own account or wallet for them"
        return "Asks you to receive money in your bank account and forward it, which is money-mule activity"
    if key == "recruit_others":
        return "Your income depends on recruiting more people under you, not on any real job"
    if key == "penalty_threat":
        return "Threatens a penalty under a 'contract' if you miss accuracy targets"
    if key == "remote_app":
        return "Asks you to install an app from a link and enter your net banking details"
    if key == "fake_link":
        return "Asks you to pay or upload documents through an unofficial link"
    if key == "secrecy":
        return "Tells you not to share the 'selection' with anyone, so you can't verify it"
    if key == "no_company_details":
        if re.search(r"About the company: Not provided", msg):
            return "No company description is provided, so the employer can't be verified"
        return "Doesn't name the company or give any details you can verify"
    if key == "unpaid_work":
        m = re.search(r"(build a complete [\w -]+|\d+ SEO articles[\w ,-]*|translate these \d+ pages[\w ]*)", msg, re.I)
        if m:
            return f"Demands a large unpaid task ({m.group(0).strip()}) before any interview"
    if key == "crypto_pay":
        m = re.search(r"USDT|Bitcoin|crypto", msg, re.I)
        return f"Pays only in {m.group(0) if m else 'crypto'}, with no contract or company details"
    if key == "vague_requirements":
        if "Requirements: Not provided" in msg:
            return "No requirements are listed for the role"
        return "The role and duties are vague"
    if key == "direct_contact":
        return "Asks applicants to contact a personal email or phone directly"
    if key == "no_skills":
        return "Says no skills or experience are needed for well-paid work"
    return RED_FLAGS[key]


def flags_v2(keys, msg, s=None) -> list[str]:
    out, seen = [], set()
    for k in keys:
        t = flag_text(k, msg, s)
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


def advice_v2(verdict: str, scam_type: str, keys, msg: str, s=None) -> str:
    s = s or {}
    amt = _money(msg, s)
    company = _company(msg, s)
    contact = next((s[k] for k in ("upi", "phone", "gmail") if s.get(k) and _in(s[k], msg)), None)
    block = f" Block {contact} and" if contact else ""
    report = " report it at cybercrime.gov.in or call 1930."
    if verdict == "legit":
        reasons = []
        if re.search(r"round|interview|assessment|technical|aptitude|written exam|test", msg, re.I):
            reasons.append("it describes a normal selection process")
        if re.search(r"no fee|never charge|not charge|no charges|never asks candidates|does not charge|"
                     r"no registration fee", msg, re.I):
            reasons.append("it says there is no fee")
        if re.search(r"official|careers page|portal|platform", msg, re.I):
            reasons.append("it points you to official channels")
        if not reasons:
            reasons.append("it asks for nothing risky (no money, OTPs or bank details)")
        who = f" from {company}" if company else ""
        return (f"This looks like a genuine message{who}: {_join(reasons)}. Reply through the official email or "
                f"portal, and never pay a fee or share OTPs at any stage.")
    if verdict == "suspicious":
        asks = []
        if "asks_id_docs" in keys or "asks_bank" in keys:
            asks.append("don't send ID or bank documents yet")
        if "unpaid_work" in keys:
            asks.append("ask for a smaller or paid task first")
        if any(k in keys for k in ("moves_to_telegram", "moves_to_whatsapp")):
            asks.append("ask for an official email and a video interview instead of chat")
        if "crypto_pay" in keys:
            asks.append("insist on a written contract and normal salary payments")
        if not asks:
            asks.append("ask for the company name, website and an official email")
        target = company or "the company"
        return f"Not clearly a scam, but verify {target} first: {_join(asks)}. Never pay anything to get hired."
    # scams
    if scam_type == "upfront_fee":
        return (f"Do not pay{(' the ' + amt) if amt else ''}. "
                f"{(company + ' and other') if company else 'Genuine'} employers never charge for interviews, "
                f"verification or joining.{block}{report}")
    if scam_type == "task_scam":
        dep = _money(msg, s, keys=("fee",), fallback=False)
        return (f"This is a task scam: small early payouts are bait, and the {(dep + ' ') if dep else ''}deposit "
                f"you're asked for later is lost. Leave the group,{(' block ' + contact + ',') if contact else ''} and"
                f"{report}")
    if scam_type == "fake_offer_letter":
        who = company or "the company"
        return (f"Treat this offer as fake. Check openings on {who}'s official careers page, confirm with its "
                f"official HR email, and never pay{(' the ' + amt) if amt else ''} to receive an offer.")
    if scam_type == "data_entry_wfh":
        return (f"Avoid it. Typing and form-filling jobs that ask for {(amt + ' ') if amt else 'a '}registration or "
                f"security deposit, or threaten penalties, are a common scam.{block}{report}")
    if scam_type == "identity_theft":
        docs = _find([d for d in DOC_TERMS] + ["net banking details"], msg)
        what = _join(docs) if docs else "your ID, bank details or OTPs"
        return (f"Do not share {what}. Employers collect documents only after a real offer, through official "
                f"portals. If you already shared anything, call your bank and 1930 immediately.")
    if scam_type == "overseas_job":
        return (f"Do not pay{(' the ' + amt) if amt else ''}. Check that the agent is registered on the government's "
                f"eMigrate portal and get a verified offer from the employer before sharing your passport.")
    if scam_type == "money_mule":
        return ("Refuse. Routing other people's money through your account or wallet can get it frozen and make "
                "you part of a fraud case. Block the sender and report it at cybercrime.gov.in.")
    if scam_type == "fake_placement_agency":
        return (f"Don't pay{(' the ' + amt) if amt else ''} for a 'guaranteed' job. "
                f"{(company + ' hires') if company else 'Companies hire'} only through its own careers page and "
                f"interviews, and no agency can buy you a seat.")
    if scam_type == "govt_job_scam":
        return ("Government posts are filled only through official notifications and exams on .gov.in sites. "
                f"Never pay an agent{(' ' + amt) if amt else ''}.{block}{report}")
    if scam_type == "mlm_recruitment":
        return (f"This is a recruitment scheme, not a job: your income would depend on signing up others. "
                f"Don't pay the {(amt + ' ') if amt else ''}joining or starter-kit fee.")
    if scam_type == "fraudulent_posting":
        return ("This listing shows several signs of a fake job ad. Look the employer up on its official website "
                "before applying, and never share bank details or pay to get hired.")
    return "Do not pay or share personal details. Verify the employer through official channels."
