"""Template generator for India-specific job messages (scam, suspicious, legit).

Each archetype has several templates. The LAST template of every archetype is
reserved for the test set and never used in training, so test scores measure
generalisation to unseen phrasings rather than memorised templates.

All people, phone numbers, UPI IDs and email handles are randomly generated.
Phone numbers are partly masked. Well-known company names appear in BOTH
scam (impersonation) and legit messages so the model cannot learn
"brand name = scam".
"""
from __future__ import annotations

import random
import string

from jobkavach_common import RED_FLAGS
from specifics import advice_v2, flags_v2

# ---------------------------------------------------------------- slot pools
FIRST_NAMES = [
    "Priya", "Rahul", "Ananya", "Arjun", "Sneha", "Vikram", "Kavya", "Rohit", "Divya", "Aditya",
    "Pooja", "Karthik", "Meera", "Sandeep", "Nisha", "Harish", "Lakshmi", "Imran", "Fatima", "Rakesh",
    "Shruti", "Manoj", "Deepa", "Suresh", "Ayesha", "Naveen", "Ritika", "Gaurav", "Swati", "Abhishek",
    "Tanvi", "Vivek", "Anjali", "Siddharth", "Bhavana", "Mohit", "Keerthi", "Rajesh", "Neha", "Farhan",
]
LAST_NAMES = [
    "Sharma", "Reddy", "Iyer", "Patel", "Nair", "Gupta", "Kumar", "Singh", "Rao", "Menon",
    "Das", "Joshi", "Khan", "Shetty", "Verma", "Pillai", "Banerjee", "Kulkarni", "Hegde", "Mishra",
]
BRANDS = [
    "TCS", "Infosys", "Wipro", "Accenture", "HCLTech", "Amazon", "Flipkart", "Reliance Jio",
    "HDFC Bank", "ICICI Bank", "Swiggy", "Zomato", "Deloitte", "Tech Mahindra", "Cognizant", "Capgemini",
]
FICTIONAL = [
    "Nimbus Analytics", "Kaveri Fintech", "Tarang Labs", "Indus Cloudworks", "Saffron Retail Tech",
    "Deccan DataWorks", "Vayu Robotics", "Mitra HealthTech", "Prism Logistics", "Banyan EdTech",
    "Neelgiri Software", "Ashoka AI Systems", "Lotus Payments", "Godavari Foods", "Pinecone Media",
]
AGENCIES = [
    "SkyRise", "GlobalHire", "Star Career", "Bright Future", "Elite Jobs", "Dream Placement",
    "Apex Manpower", "Sunrise", "Victory", "Royal Talent", "NextGen", "Unity",
]
ROLES = [
    "Data Analyst", "Software Engineer", "Customer Support Executive", "Back Office Executive",
    "HR Recruiter", "Digital Marketing Executive", "Java Developer", "Python Developer",
    "Telecaller", "Accounts Assistant", "Business Development Associate", "QA Tester",
    "Content Writer", "Graphic Designer", "Sales Executive", "Operations Associate",
    "Machine Learning Engineer", "Frontend Developer", "Data Entry Operator", "Relationship Manager",
]
CITIES = [
    "Bengaluru", "Hyderabad", "Pune", "Chennai", "Mumbai", "Noida", "Gurugram", "Kolkata",
    "Ahmedabad", "Kochi", "Jaipur", "Indore", "Coimbatore", "Lucknow", "Bhubaneswar", "Mysuru",
]
PORTALS = ["Naukri", "LinkedIn", "Indeed", "foundit", "Internshala", "Apna"]
COUNTRIES = ["Dubai", "Qatar", "Saudi Arabia", "Canada", "Poland", "Malaysia", "Kuwait", "Germany"]
OV_ROLES = ["warehouse helper", "driver", "hotel staff", "security guard", "construction worker",
            "electrician", "nurse", "delivery rider", "factory worker"]
GOVT_ROLES = ["Gram Sahayak", "Data Entry Clerk", "Junior Assistant", "Multi Tasking Staff",
              "Health Worker", "Postal Assistant", "Field Surveyor", "Office Attendant"]
GOVT_SCHEMES = ["Rural Digital Mission", "District Health Programme", "Village Survey Project",
                "State Skill Mission", "Panchayat Records Drive"]
SKILLS = ["SQL and Excel", "Python and pandas", "React and TypeScript", "Java and Spring Boot",
          "Figma and Illustrator", "SEO and Google Analytics", "Selenium and manual testing",
          "communication and MS Office"]
SECTORS = ["fintech", "healthtech", "edtech", "logistics", "agritech", "D2C retail", "SaaS"]
PROJECTS = ["food-delivery app", "e-commerce website", "CRM dashboard", "ride-booking app"]
FREELANCE = ["logo and brand kit for a bakery", "Shopify store setup", "data-cleaning script for sales reports",
             "landing page for a coaching institute", "set of 10 product explainer videos"]
UPI_SUFFIX = ["ybl", "okaxis", "paytm", "ibl", "oksbi", "axl"]


def _rand_handle(r: random.Random) -> str:
    return "".join(r.choices(string.ascii_lowercase, k=r.randint(3, 5))) + str(r.randint(10, 99))


def _phone(r: random.Random) -> str:
    return f"+91 {r.choice('6789')}XXXXX{r.randint(1000, 9999)}"


def _money(r: random.Random, lo: int, hi: int, step: int = 100) -> str:
    v = r.randrange(lo, hi + 1, step)
    return f"{v:,}".replace(",", ",")


def _date(r: random.Random) -> str:
    return f"{r.randint(2, 28)} {r.choice(['January', 'February', 'March', 'April', 'May', 'June'])} 2027"


def slots(r: random.Random, impersonate: float = 0.7) -> dict:
    first, last = r.choice(FIRST_NAMES), r.choice(LAST_NAMES)
    rfirst, rlast = r.choice(FIRST_NAMES), r.choice(LAST_NAMES)
    brand = r.choice(BRANDS)
    company = brand if r.random() < impersonate else r.choice(FICTIONAL)
    lo = r.randint(3, 8)
    return {
        "name": first,
        "recruiter": f"{rfirst} {rlast}",
        "company": company,
        "brand": brand,
        "brand2": r.choice([b for b in BRANDS if b != brand]),
        "fictional": r.choice(FICTIONAL),
        "agency": r.choice(AGENCIES),
        "role": r.choice(ROLES),
        "city": r.choice(CITIES),
        "portal": r.choice(PORTALS),
        "phone": _phone(r),
        "upi": f"{_rand_handle(r)}@{r.choice(UPI_SUFFIX)}",
        "gmail": f"hr.{_rand_handle(r)}@{r.choice(['gmail.com', 'gmail.com', 'yahoo.com', 'outlook.com'])}",
        "handle": "@" + _rand_handle(r),
        "fee": _money(r, 499, 4999, 50),
        "fee_big": _money(r, 25000, 300000, 5000),
        "fee2": _money(r, 5000, 20000, 500),
        "visa_fee": _money(r, 45000, 350000, 5000),
        "pay_day": _money(r, 1500, 8000, 100),
        "pay_day2": _money(r, 8000, 15000, 500),
        "pay_week": _money(r, 15000, 60000, 1000),
        "pay_month": _money(r, 35000, 120000, 1000),
        "task_pay": r.choice(["50", "80", "100", "150", "200", "250"]),
        "bonus": r.choice(["150", "210", "300", "450"]),
        "ctc": f"{lo}-{lo + r.randint(2, 6)}",
        "ctc_high": str(r.randint(14, 32)),
        "stipend": _money(r, 8000, 40000, 1000),
        "trial_pay": _money(r, 5000, 30000, 1000),
        "app_fee": r.choice(["100", "200", "500", "750"]),
        "n": str(r.randint(120, 4500)),
        "exp": r.choice(["0-1", "1-3", "2-4", "3-5", "5-8"]),
        "ov_role": r.choice(OV_ROLES),
        "ov_salary": r.choice(["AED 4,500", "QAR 5,000", "CAD 3,800", "EUR 2,200", "USD 2,500", "SAR 4,000"]),
        "country": r.choice(COUNTRIES),
        "govt_role": r.choice(GOVT_ROLES),
        "govt_scheme": r.choice(GOVT_SCHEMES),
        "deadline": r.choice(["today 6 PM", "tonight", "24 hours", "2 hours", "tomorrow morning"]),
        "slots": str(r.randint(2, 9)),
        "date": _date(r),
        "time": r.choice(["10:30 AM", "11:00 AM", "2:00 PM", "3:30 PM", "4:15 PM"]),
        "batch": r.choice(["2026", "2027"]),
        "cgpa": r.choice(["6.0", "6.5", "7.0", "7.5"]),
        "skill": r.choice(SKILLS),
        "sector": r.choice(SECTORS),
        "project": r.choice(PROJECTS),
        "freelance_task": r.choice(FREELANCE),
        "topic": r.choice(["RAG chatbots", "price tracking", "image classification", "a budgeting app"]),
        "product": r.choice(["a payroll tool for small shops", "AI tutoring for school kids",
                             "a cold-chain tracker", "a credit tool for farmers"]),
        "ref": f"{r.choice(['APT', 'REF', 'HR'])}/{r.randint(2026, 2027)}/{r.randint(1000, 9999)}",
        "usd": str(r.randint(600, 2500)),
        "year": r.choice(["2026", "2027"]),
    }


# ---------------------------------------------------------------- templates
# Each template: (text, [flag keys], [channels]).
# Archetype: {"verdict", "scam_type", "templates": [...]} — last template = test only.

WA, TG, SMS, EM, LI, IG, NK, POST = (
    "WhatsApp", "Telegram", "SMS", "Email", "LinkedIn message", "Instagram DM", "Naukri message", "Job portal posting")

ARCHETYPES: dict[str, dict] = {
    # ------------------------------------------------------------ SCAMS
    "upfront_fee": {
        "verdict": "scam", "scam_type": "upfront_fee", "templates": [
            ("Dear {name}, Congratulations! You have been shortlisted for the post of {role} at {company}, {city}. "
             "Salary Rs {pay_month}/month + incentives. To confirm your interview slot, pay a refundable registration "
             "fee of Rs {fee} on UPI {upi}. Only {slots} slots left, reply within {deadline}. HR {recruiter} {phone}",
             ["upfront_fee", "urgency", "personal_contact"], [WA, SMS]),
            ("Namaste {name} ji 🙏 {company} mein {role} ki vacancy hai, {city} location. Salary {pay_month} + PF. "
             "Joining se pehle training kit aur ID card ke liye ₹{fee} jama karna hoga, ye amount pehli salary ke saath "
             "wapas mil jayega. Aaj hi payment karein, kal se list band. Contact: {phone}",
             ["upfront_fee", "urgency", "personal_contact"], [WA, SMS]),
            ("Subject: Interview Call Letter - {role}\n\nDear Candidate,\nWith reference to your profile on {portal}, we are "
             "pleased to inform you that you are selected for the final round for {role} at {company}. Kindly deposit "
             "Rs {fee} towards document verification and laptop security charges before {deadline}. The amount is 100% "
             "refundable after joining. Account details will be shared on WhatsApp: {phone}\n\nRegards,\n{recruiter}\n"
             "HR Department\n{gmail}",
             ["upfront_fee", "personal_email", "urgency", "personal_contact"], [EM]),
            ("Hi {name}, this is {recruiter} from {company} recruitment cell. Your CV is selected. We charge a one-time "
             "processing fee of ₹{fee} which covers background verification and medical. After payment you will get "
             "your offer letter within 24 hours. GPay/PhonePe: {upi}",
             ["upfront_fee", "no_interview", "personal_contact"], [WA, SMS, NK]),
        ]},
    "task_scam": {
        "verdict": "scam", "scam_type": "task_scam", "templates": [
            ("Hello! I'm {recruiter} from {agency} Digital Marketing. We are hiring part-time online workers. Job: like "
             "YouTube videos and follow Instagram pages. Earn ₹{task_pay} per task, ₹{pay_day} per day. No experience "
             "needed, work from your phone. Reply YES to join our Telegram group: [telegram link]",
             ["task_based", "unrealistic_pay", "no_skills", "moves_to_telegram"], [WA, SMS, IG]),
            ("Part time job 💼 ghar baithe mobile se kamaiye ₹{pay_day} roz! Sirf Google Maps pe hotels ko 5 star rating "
             "dena hai. Har review ₹{task_pay}. Interested ho to 'Hi' bhejo aur Telegram join karo [telegram link] 👍",
             ["task_based", "unrealistic_pay", "no_skills", "moves_to_telegram"], [WA, SMS]),
            ("Welcome to {agency} Task Group 🎉 Your first 3 tasks are free and you have already earned ₹{bonus}! To unlock "
             "VIP merchant tasks with 30% commission, recharge ₹{fee} on the task platform. Higher recharge = higher "
             "profit. Withdrawal is available after you finish the current set of 22 tasks.",
             ["prepaid_tasks", "upfront_fee", "unrealistic_pay", "task_based"], [TG]),
            ("Dear job seeker, {brand} and {brand2} sellers need people to boost product ratings. Simple work, 15-20 "
             "minutes daily, salary ₹{pay_day}-₹{pay_day2} credited the same day. Age 18+, housewives and students "
             "welcome. WhatsApp {recruiter}: {phone}",
             ["task_based", "unrealistic_pay", "no_skills", "personal_contact"], [WA, SMS]),
        ]},
    "fake_offer_letter": {
        "verdict": "scam", "scam_type": "fake_offer_letter", "templates": [
            ("Subject: Offer Letter - {brand} - {role}\n\nDear {name},\nWe are delighted to offer you the position of {role} "
             "at {brand} with an annual CTC of {ctc_high} LPA. Your joining is confirmed for {date}. To dispatch your "
             "company laptop and ID card, please pay the refundable asset insurance fee of ₹{fee} by {deadline}. "
             "Failure to pay will cancel the offer.\n\nRegards,\n{recruiter}\nTalent Acquisition, {brand}\n{gmail}",
             ["impersonation", "upfront_fee", "personal_email", "urgency", "unrealistic_pay"], [EM]),
            ("{brand} HR here. Congratulations {name}, you are directly selected for {role} through our off-campus drive, "
             "no interview required. Package {ctc_high} LPA. Please send scanned Aadhaar, PAN and a cancelled cheque for "
             "onboarding, and pay ₹{fee} for the training certificate.",
             ["no_interview", "upfront_fee", "asks_id_docs", "impersonation", "unrealistic_pay"], [WA, SMS]),
            ("Hi {name}, I reviewed your profile and I'm happy to share that {brand} has approved your offer for {role} "
             "(remote, ₹{pay_month}/month). The onboarding team will contact you on WhatsApp only. Kindly purchase the "
             "work-from-home equipment from our approved vendor; the cost of ₹{fee} will be reimbursed in your first payroll.",
             ["no_interview", "upfront_fee", "moves_to_whatsapp", "impersonation"], [LI, EM]),
            ("Dear Selected Candidate, This is to inform you that your appointment at {brand}, {city} has been processed. "
             "Appointment letter no. {ref}. Please clear the pending joining formalities charges of ₹{fee} (bond + "
             "uniform) to UPI ID {upi} within 2 hours, else the seat will be allotted to a waitlisted candidate.",
             ["upfront_fee", "urgency", "personal_contact", "no_interview", "impersonation"], [SMS, WA, EM]),
        ]},
    "data_entry_wfh": {
        "verdict": "scam", "scam_type": "data_entry_wfh", "templates": [
            ("URGENT HIRING!!! Data entry / typing work from home. Earn ₹{pay_month} per month. No target, no "
             "experience, only basic typing. Laptop or mobile, anyone can do. Limited seats. Call/WhatsApp {phone}",
             ["easy_wfh", "unrealistic_pay", "no_skills", "urgency", "personal_contact"], [WA, SMS, IG]),
            ("Hello {name}, we provide form filling projects. 500 forms per project, ₹{task_pay} per form. Sign the "
             "agreement and deposit ₹{fee} as project security. If accuracy is below 90% you must pay a penalty as per "
             "the contract.",
             ["easy_wfh", "upfront_fee", "penalty_threat"], [WA, EM, SMS]),
            ("Ghar se kaam karein - copy paste aur captcha typing. Daily payment ₹{pay_day}. Bas ek baar ₹{fee} "
             "registration karna hai, ID password turant milega. Ladies, students, retired sab apply kar sakte hain. "
             "WhatsApp: {phone}",
             ["easy_wfh", "upfront_fee", "no_skills", "unrealistic_pay"], [WA, SMS]),
            ("Online job for freshers 🔥 Work 2 hrs/day on your phone, earn {pay_month}/month guaranteed. No interview, "
             "instant joining. Send your name, age and city to get the joining link [shortened link]",
             ["easy_wfh", "unrealistic_pay", "no_interview", "guaranteed"], [IG, WA, SMS]),
        ]},
    "identity_theft": {
        "verdict": "scam", "scam_type": "identity_theft", "templates": [
            ("Hi {name}, your profile is shortlisted for {role} at {company}. For HR verification please share: Aadhaar "
             "front & back, PAN card, bank passbook photo and a selfie holding your Aadhaar. You will receive an OTP from "
             "us, please share it to complete the KYC.",
             ["asks_id_docs", "asks_otp", "asks_bank", "no_interview"], [WA, SMS]),
            ("Dear applicant, to process your salary account for {company}, download the 'HR Connect' app from this link "
             "[link] and enter your net banking details. Our team will set up your salary credit remotely.",
             ["remote_app", "asks_bank", "impersonation"], [SMS, WA, EM]),
            ("Sir aapka job confirm ho gaya hai {company} mein. Joining ke liye bas OTP batao jo abhi aapke phone pe aaya "
             "hai, aur Aadhaar number bhejo verification ke liye. Jaldi karo, 10 min mein OTP expire ho jayega.",
             ["asks_otp", "asks_id_docs", "urgency", "no_interview"], [WA, SMS]),
            ("Hello, we are hiring for {role} (remote). Please fill this Google form with your full name, date of birth, "
             "Aadhaar number, PAN, bank account number and IFSC to receive the interview link: [link]",
             ["asks_id_docs", "asks_bank", "no_company_details"], [WA, TG, IG]),
        ]},
    "overseas_job": {
        "verdict": "scam", "scam_type": "overseas_job", "templates": [
            ("Golden opportunity! Jobs in {country} for {ov_role}. Salary {ov_salary} per month, free food and "
             "accommodation. Visa, ticket and medical processing charges ₹{visa_fee}, 50% advance. 100% visa guarantee. "
             "Contact {recruiter}, {agency} Overseas: {phone}",
             ["upfront_fee", "guaranteed", "personal_contact"], [WA, SMS]),
            ("Dear {name},\nYour application for {ov_role} at a reputed company in {country} is approved. Kindly remit the "
             "work permit fee of ₹{visa_fee} to our agent's account within 3 days to avoid cancellation. An interview is "
             "not required as you are directly selected.\nRegards,\n{agency} Immigration Services\n{gmail}",
             ["upfront_fee", "no_interview", "urgency", "personal_email"], [EM]),
            ("{country} mein {ov_role} ki direct company job ✈️ Salary {ov_salary}. Passport aur ₹{visa_fee} lekar office "
             "aao, 15 din mein visa pakka. Seats limited! Call {phone}",
             ["upfront_fee", "guaranteed", "urgency", "personal_contact"], [WA, SMS]),
            ("We are recruiting {ov_role}s for {country}. Package {ov_salary} + PR pathway. Pay ₹{visa_fee} for 'job "
             "offer reservation' to our consultancy. Refundable if the visa is rejected. WhatsApp only: {phone}",
             ["upfront_fee", "guaranteed", "personal_contact", "moves_to_whatsapp"], [WA, IG]),
        ]},
    "money_mule": {
        "verdict": "scam", "scam_type": "money_mule", "templates": [
            ("Hi {name}, we are hiring a Payment Processing Agent (part time, remote). You will receive customer payments "
             "in your bank account and transfer them to our company account, keeping 10% commission. Earn ₹{pay_week} "
             "per week.",
             ["money_handling", "unrealistic_pay", "no_skills"], [WA, EM, TG]),
            ("Remote job with an international company. Task: open a new bank account or crypto wallet in your name and "
             "share the login with us, we will pay you ₹{fee2} per account. Simple and legal.",
             ["money_handling", "asks_bank", "unrealistic_pay"], [TG, WA]),
            ("Part time kaam: aapke account mein paise aayenge, unko turant UPI se aage bhejna hai. Har transaction pe "
             "₹{task_pay} commission. Koi investment nahi. Interested ho to Telegram pe msg karo [telegram link]",
             ["money_handling", "moves_to_telegram"], [WA, SMS]),
            ("We are a crypto arbitrage firm hiring 'financial assistants'. You will buy USDT with the funds we send to "
             "your account and forward it to our wallet. Weekly salary ₹{pay_week}. Start today, no interview.",
             ["money_handling", "no_interview", "unrealistic_pay"], [TG, LI, WA]),
        ]},
    "fake_placement_agency": {
        "verdict": "scam", "scam_type": "fake_placement_agency", "templates": [
            ("{agency} Placements - 100% job guarantee in MNCs! Freshers and experienced. Registration fee ₹{fee}, rest of "
             "the fee after placement. Openings in {brand}, {brand2} and other top companies. Walk in with resume and fee today.",
             ["upfront_fee", "guaranteed", "urgency"], [SMS, WA, IG]),
            ("Backdoor entry available in {brand} for {role}. Package {ctc_high} LPA. Our HR contact will arrange the offer "
             "letter; you only need to pay ₹{fee_big} after the interview call. Limited seats for the {batch} batch.",
             ["upfront_fee", "guaranteed", "impersonation", "urgency", "unrealistic_pay"], [WA, TG]),
            ("Job pakki! {brand} mein seedhi bharti, bina interview. Sirf ₹{fee_big} dena hai, aadha abhi aadha joining ke "
             "baad. Bharosa rakho, 500+ logon ka placement karaya hai. Call: {phone}",
             ["no_interview", "upfront_fee", "guaranteed", "personal_contact"], [WA, SMS]),
            ("Hello {name}, we saw your resume on {portal}. We are a consultancy working with {brand}. To forward your "
             "profile to the hiring manager, buy our 'Resume Premium + Interview Assurance' plan for ₹{fee}.",
             ["upfront_fee", "guaranteed", "impersonation"], [EM, WA, NK]),
        ]},
    "govt_job_scam": {
        "verdict": "scam", "scam_type": "govt_job_scam", "templates": [
            ("Railway Group D and clerk recruitment through special quota. No exam. Selection guaranteed in 30 days. "
             "Processing charges ₹{fee_big}. Contact our office immediately: {phone}",
             ["no_interview", "guaranteed", "upfront_fee", "urgency", "personal_contact"], [SMS, WA]),
            ("Dear candidate, you are selected for the post of {govt_role} under the {govt_scheme}. Pay ₹{fee} as training "
             "and verification fee at [link] before {deadline} to receive your appointment letter.",
             ["upfront_fee", "no_interview", "urgency", "fake_link"], [SMS]),
            ("Sarkari naukri ka sunehra mauka! {govt_role} ke liye seedhi bharti, koi exam nahi. Form fee ₹{fee}, joining "
             "fee alag. Abhi WhatsApp karein {phone}",
             ["no_interview", "upfront_fee", "personal_contact"], [WA, SMS]),
            ("Your name has appeared in the merit list for {govt_role} ({govt_scheme}). To confirm your posting, deposit "
             "₹{fee_big} as a security amount in the account of our district officer. Do not share this message with others.",
             ["upfront_fee", "secrecy", "personal_contact", "no_interview"], [SMS, WA]),
        ]},
    "mlm_recruitment": {
        "verdict": "scam", "scam_type": "mlm_recruitment", "templates": [
            ("Be your own boss! Join {agency} as a Business Partner. Joining kit ₹{fee}. Earn unlimited income by adding 2 "
             "people under you, and they add 2 more. Passive income ₹{pay_month}+ monthly. Seminar this Sunday.",
             ["upfront_fee", "recruit_others", "unrealistic_pay"], [WA, IG, SMS]),
            ("Job nahi, business opportunity! Sirf ₹{fee} ka product kharido aur team banao. Jitne log join karoge utna "
             "commission. Students aur housewives ke liye best.",
             ["recruit_others", "upfront_fee"], [WA, IG]),
            ("Hiring 'Team Leaders' - work from home. Training is free; you only need to purchase the starter pack of "
             "₹{fee}. Your income comes from the sales of the people you bring in.",
             ["recruit_others", "upfront_fee", "easy_wfh"], [WA, LI, IG]),
            ("Hi {name}! Loved your Instagram profile 😊 We are expanding our wellness brand and looking for ambitious "
             "people. Earn {pay_month}/month working part time. Just a small investment of ₹{fee} to get started, and "
             "build your own team!",
             ["recruit_others", "upfront_fee", "unrealistic_pay"], [IG, WA]),
        ]},
    # ------------------------------------------------------------ SUSPICIOUS
    "susp_chat_interview": {
        "verdict": "suspicious", "scam_type": "fake_offer_letter", "templates": [
            ("Hi {name}, I'm {recruiter}, HR at {company}. Your resume looks good for {role} (remote, ₹{pay_month}/month). "
             "The interview will be conducted on Telegram chat with our manager. Please add {handle} on Telegram.",
             ["moves_to_telegram", "impersonation"], [LI, WA, EM]),
            ("Hello, we are hiring for {role}. The interview is through WhatsApp text only, no calls. Reply with your "
             "expected salary and availability.",
             ["moves_to_whatsapp", "no_company_details"], [WA, SMS]),
            ("Dear {name}, greetings from {fictional}. We'd like to interview you for {role}. Please install Telegram and "
             "wait for the hiring manager to message you; interviews are text-based for faster processing.",
             ["moves_to_telegram"], [EM, LI]),
        ]},
    "susp_vague_high_pay": {
        "verdict": "suspicious", "scam_type": "data_entry_wfh", "templates": [
            ("Remote opportunity: {role}, flexible hours, ₹{pay_month}/month. Company details will be shared after you "
             "join our onboarding group. DM me if interested.",
             ["no_company_details", "unrealistic_pay"], [LI, IG, TG]),
            ("Work from home job available, salary {pay_month}. Company ka naam interview ke baad bataayenge. Interested log "
             "apna resume WhatsApp karein {phone}",
             ["no_company_details", "personal_contact"], [WA, SMS]),
            ("Urgent opening, part time, ₹{pay_day}/day, no fixed role yet - we will assign work after you register on our "
             "portal [link]. Registration is free.",
             ["no_company_details", "unrealistic_pay", "vague_requirements"], [SMS, WA, IG]),
        ]},
    "susp_early_documents": {
        "verdict": "suspicious", "scam_type": "identity_theft", "templates": [
            ("Hi {name}, before we schedule your interview for {role}, please send a copy of your Aadhaar and PAN on this "
             "WhatsApp number for pre-verification.",
             ["asks_id_docs", "personal_contact"], [WA]),
            ("For the {role} opening, send your Aadhaar, PAN and last 3 months' bank statement to {gmail} for a background "
             "check, then we will share the interview date.",
             ["asks_id_docs", "asks_bank", "personal_email"], [EM, NK]),
            ("Dear candidate, kindly upload your Aadhaar and PAN to the link below to receive your interview slot for "
             "{role} at {fictional}: [link]",
             ["asks_id_docs", "fake_link"], [SMS, EM]),
        ]},
    "susp_unpaid_work": {
        "verdict": "suspicious", "scam_type": "none", "templates": [
            ("Thanks for applying for {role} at {fictional}. As the next step, please build a complete {project} with "
             "login, payments and an admin panel. Deadline 10 days. This is unpaid and needed before any interview.",
             ["unpaid_work"], [EM]),
            ("Hi {name}, for the content writer role please submit 15 SEO articles of 1,500 words each as a 'trial'. If "
             "selected we will pay you from next month.",
             ["unpaid_work", "vague_requirements"], [EM, WA, LI]),
            ("As part of our selection, translate these 40 pages of documents into Hindi within 3 days. The trial task is "
             "unpaid; shortlisted candidates will be called for an interview.",
             ["unpaid_work"], [EM, WA]),
        ]},
    "susp_crypto_pay": {
        "verdict": "suspicious", "scam_type": "money_mule", "templates": [
            ("Remote job with a Dubai-based firm, salary paid in USDT every week ({usd} USD). Role: online assistant. "
             "Send your Telegram username.",
             ["crypto_pay", "no_company_details", "moves_to_telegram"], [LI, IG, WA]),
            ("We pay freelancers in crypto only. Simple online assistant work, 3 hours a day. Interested? Reply with your "
             "wallet address.",
             ["crypto_pay", "no_company_details", "vague_requirements"], [TG, IG]),
            ("Hiring a virtual assistant for a foreign client. Pay {usd} USD a month, settled in Bitcoin. Company details "
             "are confidential for now.",
             ["crypto_pay", "no_company_details"], [LI, EM, WA]),
        ]},
    # ------------------------------------------------------------ LEGIT
    "legit_recruiter": {
        "verdict": "legit", "scam_type": "none", "templates": [
            ("Hi {name},\nI'm {recruiter} from the talent acquisition team at {company}. I came across your profile on "
             "{portal} and think you could be a good fit for our {role} opening in {city} ({exp} years). The process has "
             "three rounds: an online assessment, a technical interview and an HR discussion. If you're interested, "
             "please reply with your updated resume and notice period. There is no fee at any stage of our hiring process."
             "\nBest regards,\n{recruiter}", [], [EM, LI, NK]),
            ("Hello {name}, hope you are doing well! We have an opening for {role} at {company}, {city}. CTC range {ctc} "
             "LPA depending on experience. Interested? Let me know a good time for a 15-minute call this week. "
             "Job description: [link]", [], [LI, EM, NK]),
            ("Hi {name}, main {recruiter}, {company} se. Hamare paas {role} ki opening hai {city} mein, {exp} saal "
             "experience chahiye. Agar interested ho toh apna CV share karo, phir hum technical round schedule karenge.",
             [], [WA, LI]),
            ("Dear {name},\nThank you for applying to {company} for the {role} position. We'd like to invite you to the "
             "first round, a 45-minute technical interview with our engineering team. Please choose a slot using the "
             "scheduling link below. Feel free to reach out with any questions.\n[link]\nRegards,\n{recruiter}, "
             "Recruiting Team", [], [EM]),
        ]},
    "legit_interview": {
        "verdict": "legit", "scam_type": "none", "templates": [
            ("Hi {name}, your interview for {role} at {company} is confirmed for {date} at {time} on Microsoft Teams. "
             "Panel: {recruiter} (Engineering Manager). Please keep your ID handy for verification at the start of the "
             "call. All the best!", [], [EM, WA]),
            ("Interview Invite | {company} | {role}\nDate: {date}, Time: {time}\nMode: Google Meet [link]\nRounds: "
             "Technical (60 min), followed by HR (30 min).\nPlease confirm your availability by replying to this email.",
             [], [EM]),
            ("Dear {name}, this is to confirm your onsite interview at our {city} office on {date}, {time}. Please carry a "
             "printed copy of your resume and a government photo ID for the visitor pass at reception. Contact "
             "{recruiter} if you need to reschedule.", [], [EM, SMS]),
        ]},
    "legit_campus": {
        "verdict": "legit", "scam_type": "none", "templates": [
            ("Dear Students, {company} is conducting a campus recruitment drive for the {batch} batch for the role of "
             "{role}. Eligibility: {cgpa}+ CGPA, no active backlogs. CTC: {ctc} LPA. Register on the placement portal by "
             "{date}. Process: aptitude test, technical interview, HR. - Training & Placement Cell", [], [EM, WA]),
            ("Placement update: {company} off-campus hiring for {batch} graduates ({role}). Apply only through the "
             "official careers page. The company does not charge any fee for applications.", [], [WA, EM, TG]),
            ("Hi all, pre-placement talk by {company} on {date} at 10 AM in the seminar hall, followed by the online "
             "test. Shortlisted students will be informed by the placement cell.", [], [WA, EM]),
        ]},
    "legit_referral": {
        "verdict": "legit", "scam_type": "none", "templates": [
            ("Hey {name}! My team at {company} is hiring a {role}. I can refer you internally - send me your resume and "
             "I'll put it in. The process is usually 2-3 rounds.", [], [WA, LI]),
            ("Bhai, hamare yahan {company} mein {role} ki opening hai. Tera profile fit lagega. Resume bhej, main referral "
             "daal deta hoon. Interview ke rounds hote hain, tayari karke rakhna.", [], [WA]),
            ("Hi {name}, long time! We're hiring for {role} in {city}. If you're open to a change, I can refer you; the HR "
             "team will reach out for the first round.", [], [LI, WA]),
        ]},
    "legit_offer": {
        "verdict": "legit", "scam_type": "none", "templates": [
            ("Dear {name},\nCongratulations! Following your interviews, we are pleased to offer you the position of {role} "
             "at {company}, {city}, with an annual CTC of {ctc} LPA. Please find the detailed offer letter attached. "
             "Kindly accept the offer through the candidate portal by {date}. Your joining date is subject to successful "
             "background verification. Please note that {company} never asks candidates for any payment.\nWarm regards,"
             "\nHR Team", [], [EM]),
            ("Hi {name}, great news - the team loved your interviews and we'd like to make you an offer for {role}. I'll "
             "send the formal letter from my official email today. Let me know if you'd like to discuss the "
             "compensation breakup.", [], [WA, LI, EM]),
            ("Dear {name}, your offer for the {role} internship at {company} has been released on the portal. Stipend: "
             "₹{stipend}/month. Please upload your college NOC and ID proof on the portal for onboarding. Reach out to "
             "{recruiter} with any questions.", [], [EM]),
        ]},
    "legit_startup": {
        "verdict": "legit", "scam_type": "none", "templates": [
            ("Hi {name}, I'm the co-founder of {fictional}, a {sector} startup in {city}. We're hiring a {role} (₹{stipend}"
             "/month internship, 6 months, possible full-time). Would you be up for a 20-minute chat this week? Here's our "
             "website and the JD: [link]", [], [LI, EM]),
            ("Hey {name}! Saw your GitHub project on {topic}. We're a small team at {fictional} building {product}. Hiring "
             "a {role} - a paid trial project of 1 week (₹{trial_pay}) followed by an interview with the CTO. Interested?",
             [], [LI, EM, WA]),
            ("Hi {name}, we're {fictional} ({sector}, seed-funded). We're looking for a {role} in {city}. Process: short "
             "intro call, a take-home task (~3 hours), and a final interview. Happy to share more if you're interested.",
             [], [LI, EM]),
        ]},
    "legit_govt": {
        "verdict": "legit", "scam_type": "none", "templates": [
            ("Recruitment notification: applications are invited for {n} posts of {govt_role}. Apply online only through "
             "the official recruitment website. Application fee: ₹{app_fee} (exempted for SC/ST/PwBD/women candidates), "
             "payable online on the official portal. Selection through a written exam and document verification. Beware "
             "of fraudsters promising jobs for money.", [], [POST, SMS]),
            ("Exam update: admit cards for the {govt_role} written examination are now available on the official website. "
             "Candidates should download them using their registration number and date of birth. No agent or middleman "
             "is authorised.", [], [SMS, POST]),
            ("Dear candidate, your application for {govt_role} has been received. Application number {ref}. The written "
             "exam schedule will be published on the official website. Keep checking the website and do not respond to "
             "calls asking for money.", [], [SMS, EM]),
        ]},
    "legit_staffing": {
        "verdict": "legit", "scam_type": "none", "templates": [
            ("Hi {name}, I'm {recruiter} from {fictional} Staffing. We're hiring for a 6-month contract role of {role} with "
             "our client in {city}, ₹{pay_month}/month, extendable. We never charge candidates; our fees are paid by the "
             "client. Shall I share the JD?", [], [LI, WA, NK]),
            ("Hello {name}, we're a recruitment partner for {company}. Opening: {role}, {city}, {exp} years. If "
             "shortlisted, you'll interview directly with {company}'s team. No charges at any stage.", [], [EM, NK, LI]),
            ("Dear {name}, thanks for speaking with me today. As discussed, I've submitted your profile to our client for "
             "the {role} position. The client's team will schedule the technical round. Feel free to call me if you have "
             "questions.", [], [EM, WA]),
        ]},
    "legit_updates": {
        "verdict": "legit", "scam_type": "none", "templates": [
            ("Dear {name}, thank you for interviewing for {role} at {company}. After careful consideration we've decided to "
             "move forward with other candidates. We'll keep your profile for future openings.", [], [EM]),
            ("Hi {name}, thanks for completing the online assessment. You've been shortlisted for the technical interview; "
             "our team will share slots within 2 working days.", [], [EM, SMS, NK]),
            ("Hi {name}, quick update: the hiring manager is reviewing feedback from your final round. We expect to get "
             "back to you by {date}. Thanks for your patience!", [], [EM, WA, LI]),
        ]},
    "legit_posting": {
        "verdict": "legit", "scam_type": "none", "templates": [
            ("Internship opening: {role} intern at {fictional}, {city} (hybrid). Duration: 3 months. Stipend: ₹{stipend}/"
             "month. Skills: {skill}. Apply with your resume and a short note on a project you've built.", [], [POST, LI]),
            ("We're hiring interns! {fictional} is looking for {role} interns for summer {year}. Stipend ₹{stipend}/month, "
             "certificate and PPO opportunity. Selection: assignment + interview.", [], [POST, LI, IG]),
            ("Job posting: {role} (fresher), {fictional}, {city}. Salary {ctc} LPA. Requirements: {skill}. Apply through "
             "our careers page; shortlisted candidates will be contacted for interviews.", [], [POST, LI]),
        ]},
    "legit_freelance": {
        "verdict": "legit", "scam_type": "none", "templates": [
            ("Hi {name}, I liked your portfolio. I need a {freelance_task}. Budget ₹{trial_pay}, milestone-based through "
             "the platform's escrow. Can you share an estimate and timeline?", [], [EM, LI]),
            ("Hello, we're looking for a freelance {role} for a 2-week project. Payment through the platform after each "
             "milestone is approved. Please share samples of similar work.", [], [EM, LI, POST]),
            ("Hi {name}, project inquiry: {freelance_task}. We'll pay 30% upfront to you and the rest on delivery, all "
             "through the platform. Interested?", [], [EM, LI]),
        ]},
    "legit_walkin": {
        "verdict": "legit", "scam_type": "none", "templates": [
            ("Walk-in Drive | {company} | {role}\nDate: {date}, 10 AM - 2 PM\nVenue: {company} office, {city}\n"
             "Experience: {exp} years\nCarry: updated resume, a photo ID and a passport-size photo. No registration fee.",
             [], [POST, WA, SMS]),
            ("Hiring freshers for customer support (English + Hindi), {city}. Walk-in interviews Monday to Friday, "
             "11 AM - 3 PM at {fictional} BPO. Salary {ctc} LPA + night shift allowance. Rounds: HR, voice test, "
             "operations.", [], [POST, WA]),
            ("Walk-in for {role} at {fictional}, {city}, this Saturday. Rounds: written test and two interviews. Bring your "
             "resume and ID proof. Salary as per industry standards.", [], [POST, WA, SMS]),
        ]},
}

ADVICE = {
    "upfront_fee": [
        "Do not pay anything. Genuine employers never charge for interviews, joining or training. Report the number on cybercrime.gov.in or call 1930.",
        "This is a classic fee scam. Stop replying, do not send money, and report it at cybercrime.gov.in or the 1930 helpline.",
    ],
    "task_scam": [
        "This is a task scam. You may get small payouts at first, but you will be asked to deposit money and lose it. Leave the group and report it at cybercrime.gov.in or 1930.",
        "Do not join or deposit anything. Paid like/review tasks are a known fraud pattern. Block the sender and report it on cybercrime.gov.in.",
    ],
    "fake_offer_letter": [
        "Treat this offer as fake. Check openings only on the company's official careers site, confirm with its official HR email, and never pay for an offer.",
        "Real companies do not send offers without interviews or ask for fees. Verify directly with the company's official website before doing anything.",
    ],
    "data_entry_wfh": [
        "Avoid this. Easy typing jobs with high pay and a fee or penalty contract are a common scam. Do not pay or sign anything.",
        "Do not register or pay. Genuine data-entry work pays modestly and never asks for deposits. Report the sender if they keep messaging.",
    ],
    "identity_theft": [
        "Do not share your Aadhaar, PAN, bank details or any OTP. Employers collect documents only after a real offer, through official portals. Report it at 1930 if you already shared something.",
        "Never share OTPs or banking logins with a recruiter. If you shared anything, call your bank and the 1930 helpline immediately.",
    ],
    "overseas_job": [
        "Do not pay. Check that the agent is a registered recruiting agent on the eMigrate portal and verify the employer before sharing your passport.",
        "Overseas jobs promising guaranteed visas for large fees are a common trap. Verify the agent on eMigrate and never pay before a verified offer.",
    ],
    "money_mule": [
        "Refuse. Moving other people's money through your account can make you part of fraud and get your account frozen. Report it at cybercrime.gov.in.",
        "This is money-mule recruitment, not a job. Never lend your bank account or wallet. Block and report the sender.",
    ],
    "fake_placement_agency": [
        "Do not pay for a job guarantee. Companies hire through their own processes, and no consultancy can buy you a seat. Apply directly on official careers pages.",
        "No legitimate agency guarantees jobs for money. Check the company's official site and report the agency if it keeps asking for fees.",
    ],
    "govt_job_scam": [
        "Government jobs are filled only through official notifications and exams. Check the official recruitment website and never pay an agent.",
        "There is no 'direct selection' for government posts. Ignore this and report it at cybercrime.gov.in or 1930.",
    ],
    "mlm_recruitment": [
        "This is a recruitment-based scheme, not a job. Your income would depend on bringing in others. Do not pay the joining fee.",
        "Avoid it. Paying to join and earning by recruiting people is a pyramid-style scheme, and most people lose money.",
    ],
    "fraudulent_posting": [
        "This posting shows signs of a fake job ad. Verify the company independently and never share personal or bank details or pay any fee.",
        "Be careful with this listing. Look up the employer on its official website before applying, and never pay to get hired.",
    ],
    "suspicious": [
        "Some warning signs here. Verify the company and the recruiter on official channels before sharing documents or doing any work, and never pay anything.",
        "Proceed with caution. Ask for an official email, a company website and a proper interview before sharing personal details.",
    ],
    "legit": [
        "This looks like a normal hiring message. Still, apply only through official channels and never pay any fee to get a job.",
        "No obvious scam signs. As always, confirm details with the company's official website and do not share OTPs or bank details.",
        "Looks genuine. Go ahead, but verify the recruiter's official email and never pay for interviews or offers.",
    ],
}


def _style(text: str, r: random.Random, verdict: str) -> str:
    """Light, label-independent noise so style is not a shortcut."""
    roll = r.random()
    if roll < 0.08:
        text = text.lower()
    elif roll < 0.12 and verdict != "legit":
        text = text.upper()
    if r.random() < 0.10:
        text = text.replace(". ", ".. ", 1)
    if r.random() < 0.06:
        text = r.choice(["🙏 ", "👋 ", "✅ "]) + text
    return text


def risk_for(verdict: str, n_flags: int, r: random.Random) -> int:
    if verdict == "scam":
        return max(70, min(98, 72 + 5 * n_flags + r.randint(-3, 3)))
    if verdict == "suspicious":
        return max(35, min(68, 40 + 7 * n_flags + r.randint(-4, 4)))
    return r.randint(3, 18)


def generate(split: str, per_archetype: dict[str, int], seed: int, targets: str = "v1") -> list[dict]:
    """Generate rows. split='train' uses all templates but the last; 'test' uses only the last."""
    r = random.Random(seed)
    rows, seen = [], set()
    for key, arch in ARCHETYPES.items():
        templates = arch["templates"][:-1] if split == "train" else arch["templates"][-1:]
        n = per_archetype.get(arch["verdict"], 0)
        attempts = 0
        made = 0
        while made < n and attempts < n * 20:
            attempts += 1
            text, flags, channels = r.choice(templates)
            s = slots(r)
            msg = _style(text.format(**s), r, arch["verdict"])
            if msg in seen:
                continue
            seen.add(msg)
            verdict, stype = arch["verdict"], arch["scam_type"]
            adv_key = stype if verdict == "scam" else verdict
            row = {
                "source": "synthetic_india",
                "archetype": key,
                "channel": r.choice(channels),
                "message": msg,
                "verdict": verdict,
                "scam_type": stype,
                "red_flags": [RED_FLAGS[f] for f in flags],
                "risk_score": risk_for(verdict, len(flags), r),
                "advice": r.choice(ADVICE[adv_key]),  # always drawn so v1/v2 share one RNG stream
            }
            if targets == "v2":
                row["red_flags"] = flags_v2(flags, msg, s)
                row["advice"] = advice_v2(verdict, stype, flags, msg, s)
            rows.append(row)
            made += 1
    return rows
