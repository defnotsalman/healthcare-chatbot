import re
import json
import uuid
import os
from difflib import SequenceMatcher

RULES_FILE = os.path.join(os.path.dirname(__file__), 'rules.json')

class RulesEngine:
    def __init__(self):
        self.rules = self._load_rules()

    def _load_rules(self):
        if os.path.exists(RULES_FILE):
            with open(RULES_FILE) as f:
                return json.load(f)
        return self._default_rules()

    def _save_rules(self):
        with open(RULES_FILE, 'w') as f:
            json.dump(self.rules, f, indent=2)

    def _similarity(self, a, b):
        return SequenceMatcher(None, a.lower(), b.lower()).ratio()

    def _keyword_match(self, message, keywords):
        message_lower = message.lower()
        score = 0
        for kw in keywords:
            if kw.lower() in message_lower:
                score += 1
            else:
                for word in message_lower.split():
                    if self._similarity(word, kw) > 0.82:
                        score += 0.6
        return score

    def get_response(self, message, context={}):
        best_rule = None
        best_score = 0

        for rule in self.rules:
            if not rule.get('active', True):
                continue
            score = self._keyword_match(message, rule['keywords'])
            if rule.get('patterns'):
                for pattern in rule['patterns']:
                    if re.search(pattern, message, re.IGNORECASE):
                        score += 2
            if rule.get('context_required'):
                if context.get('current_intent') != rule['context_required']:
                    score *= 0.3
            if score > best_score:
                best_score = score
                best_rule = rule

        if best_score < 0.5 or best_rule is None:
            return {
                'message': "I'm sorry, I didn't quite understand that. Could you rephrase your question? You can ask me about:\n• Booking or cancelling appointments\n• Doctor information\n• Medical services\n• Emergency help\n• Insurance and billing",
                'intent': 'fallback',
                'quick_replies': ['Book an appointment', 'Find a doctor', 'Emergency help', 'Contact us'],
                'context': context
            }

        response = best_rule['response']
        new_context = {**context, 'current_intent': best_rule['intent']}
        if best_rule.get('context_sets'):
            new_context.update(best_rule['context_sets'])

        return {
            'message': response,
            'intent': best_rule['intent'],
            'quick_replies': best_rule.get('quick_replies', []),
            'context': new_context
        }

    def get_rules_list(self):
        return [{'id': r['id'], 'intent': r['intent'], 'keywords': r['keywords'],
                 'response': r['response'][:80]+'...', 'active': r.get('active', True)} for r in self.rules]

    def add_rule(self, data):
        rule = {
            'id': str(uuid.uuid4())[:8],
            'intent': data['intent'],
            'keywords': data['keywords'],
            'patterns': data.get('patterns', []),
            'response': data['response'],
            'quick_replies': data.get('quick_replies', []),
            'active': True
        }
        self.rules.append(rule)
        self._save_rules()
        return {'status': 'ok', 'id': rule['id']}

    def update_rule(self, rule_id, data):
        for i, rule in enumerate(self.rules):
            if rule['id'] == rule_id:
                self.rules[i].update(data)
                self._save_rules()
                return {'status': 'ok'}
        return {'status': 'not found'}, 404

    def delete_rule(self, rule_id):
        self.rules = [r for r in self.rules if r['id'] != rule_id]
        self._save_rules()
        return {'status': 'ok'}

    def _default_rules(self):
        rules = [
            # GREETINGS
            {
                "id": "r001", "intent": "greeting", "active": True,
                "keywords": ["hello", "hi", "hey", "good morning", "good afternoon", "good evening", "greetings", "howdy"],
                "patterns": [r"^(hi|hey|hello|yo)\b"],
                "response": "👋 Hello! Welcome to **MediCare Assistant**, your 24/7 healthcare appointment helper!\n\nI can help you with:\n• 📅 Book or manage appointments\n• 🔍 Find the right doctor or specialist\n• 💊 Medication and prescription queries\n• 🚨 Emergency guidance\n• 💳 Insurance and billing questions\n\nWhat would you like help with today?",
                "quick_replies": ["Book an appointment", "Find a doctor", "Emergency help", "My appointments"]
            },
            # APPOINTMENT BOOKING
            {
                "id": "r002", "intent": "book_appointment", "active": True,
                "keywords": ["book", "schedule", "appointment", "reserve", "set up", "arrange", "make an appointment"],
                "patterns": [r"book.*(appointment|visit|slot)", r"schedule.*(appointment|doctor|visit)"],
                "response": "📅 I'd be happy to help you **book an appointment**!\n\nPlease choose the type of appointment:\n\n• **General Consultation** — Routine check-up or common illness\n• **Specialist Visit** — Cardiologist, Orthopedist, Dermatologist, etc.\n• **Dental Care** — Cleaning, fillings, or oral health\n• **Mental Health** — Therapy, counseling, psychiatry\n• **Diagnostics** — Lab tests, X-rays, MRI, ultrasound\n• **Pediatrics** — For children under 18\n\nYou can also call us at **1-800-MEDICARE** or visit **medicare-clinic.com/book**.",
                "quick_replies": ["General consultation", "Find a specialist", "Dental appointment", "Lab tests"]
            },
            # CANCEL APPOINTMENT
            {
                "id": "r003", "intent": "cancel_appointment", "active": True,
                "keywords": ["cancel", "cancellation", "reschedule", "postpone", "change appointment", "move appointment"],
                "patterns": [r"cancel.*(appointment|visit|booking)", r"reschedule.*(appointment|visit)"],
                "response": "❌ To **cancel or reschedule** your appointment:\n\n**Online (Fastest):**\n1. Log in to your patient portal at **myhealth.medicare-clinic.com**\n2. Go to *My Appointments*\n3. Select the appointment and choose *Cancel* or *Reschedule*\n\n**By Phone:**\nCall **1-800-MEDICARE** (Mon–Sat, 7am–8pm)\n\n**Important:** Please cancel at least **24 hours in advance** to avoid a $25 no-show fee.\n\nDo you need help with anything else?",
                "quick_replies": ["Book new appointment", "Rescheduling policy", "Contact reception"]
            },
            # EMERGENCY
            {
                "id": "r004", "intent": "emergency", "active": True,
                "keywords": ["emergency", "urgent", "chest pain", "heart attack", "can't breathe", "unconscious", "severe pain", "ambulance", "911", "critical"],
                "patterns": [r"(chest|heart).*(pain|attack)", r"can.t breathe", r"emergency"],
                "response": "🚨 **MEDICAL EMERGENCY — ACT IMMEDIATELY**\n\n**Call 911 now** or go to your nearest Emergency Room!\n\n**Signs requiring immediate help:**\n• Chest pain or pressure\n• Difficulty breathing\n• Loss of consciousness\n• Severe bleeding\n• Stroke symptoms (face drooping, arm weakness, speech difficulty)\n\n**Our Emergency Line:** 1-800-MED-EMER (24/7)\n**Nearest ER:** St. Mary's Hospital — 0.8 miles from city center\n\n⚠️ *Do NOT wait — call emergency services immediately.*",
                "quick_replies": ["Find nearest ER", "Urgent care options", "Call advice nurse"]
            },
            # DOCTORS LIST
            {
                "id": "r005", "intent": "find_doctor", "active": True,
                "keywords": ["doctor", "physician", "specialist", "find doctor", "who is", "which doctor", "recommend a doctor"],
                "patterns": [r"find.*(doctor|physician|specialist)", r"(which|what|who).*(doctor|physician)"],
                "response": "🩺 Here are our **available specialists**:\n\n| Specialty | Doctor | Available |\n|-----------|--------|----------|\n| 💓 Cardiology | Dr. Sarah Chen | Mon, Wed, Fri |\n| 🦴 Orthopedics | Dr. James Patel | Tue, Thu |\n| 🧠 Neurology | Dr. Maria Santos | Mon–Wed |\n| 👶 Pediatrics | Dr. Lisa Park | Mon–Sat |\n| 🩻 Radiology | Dr. Tom Williams | Daily |\n| 🧬 Oncology | Dr. Anna Rivera | Wed, Fri |\n| 🦷 Dentistry | Dr. Kevin Moore | Mon–Fri |\n| 🧘 Psychiatry | Dr. Grace Kim | Tue, Thu, Sat |\n\nWould you like to book with a specific doctor?",
                "quick_replies": ["Book with a doctor", "Cardiologist", "Pediatrician", "General doctor"]
            },
            # CLINIC HOURS
            {
                "id": "r006", "intent": "hours", "active": True,
                "keywords": ["hours", "open", "close", "timing", "when", "schedule", "working hours", "clinic hours", "office hours"],
                "patterns": [r"(what|when).*(hour|time|open|close)", r"(open|close).*(time|hour)"],
                "response": "🕐 **MediCare Clinic Hours:**\n\n| Day | Hours |\n|-----|-------|\n| Monday–Friday | 7:00 AM – 8:00 PM |\n| Saturday | 8:00 AM – 5:00 PM |\n| Sunday | 9:00 AM – 2:00 PM |\n| Public Holidays | Emergency only |\n\n🚨 **Emergency Department:** Open 24/7, 365 days a year\n\n📞 **After-hours advice line:** 1-800-NURS-HELP\n\nFor the fastest service, arrive before 10 AM or after 3 PM to avoid peak hours.",
                "quick_replies": ["Book appointment", "Emergency hours", "Contact us"]
            },
            # LOCATION
            {
                "id": "r007", "intent": "location", "active": True,
                "keywords": ["where", "location", "address", "directions", "how to get", "map", "clinic address", "find us"],
                "patterns": [r"where.*(clinic|hospital|located|find)", r"(address|location|directions)"],
                "response": "📍 **MediCare Clinic Locations:**\n\n**Main Campus:**\n🏥 123 Healthcare Blvd, Medical District\nCity, State 12345\n\n**North Branch:**\n🏥 456 Wellness Ave, North Quarter\nCity, State 12346\n\n**Getting Here:**\n• 🚗 Free parking available (Lot A & B)\n• 🚌 Bus lines 12, 34, 67 stop outside\n• 🚇 Metro: Healthcare Station (Blue Line)\n\n**Google Maps:** maps.medicare-clinic.com\n\nAmbulatory patients should use the main entrance on Healthcare Blvd.",
                "quick_replies": ["Get directions", "Parking info", "Public transport"]
            },
            # INSURANCE
            {
                "id": "r008", "intent": "insurance", "active": True,
                "keywords": ["insurance", "coverage", "insured", "policy", "plan", "network", "in-network", "out-of-network", "covered"],
                "patterns": [r"(insurance|coverage|plan).*(accept|cover|network)", r"accept.*(insurance|plan)"],
                "response": "💳 **Accepted Insurance Plans:**\n\n**Major Providers:**\n• Blue Cross Blue Shield ✅\n• Aetna ✅\n• United Healthcare ✅\n• Cigna ✅\n• Humana ✅\n• Medicare & Medicaid ✅\n• Kaiser Permanente ✅\n\n**Important Notes:**\n• Always bring your insurance card to appointments\n• Co-pays are due at time of service\n• Pre-authorization may be required for specialist visits\n• We offer **financial assistance** for uninsured patients\n\n📞 Insurance queries: **1-800-INS-HELP**",
                "quick_replies": ["Check my coverage", "Billing questions", "Financial assistance", "Self-pay options"]
            },
            # PRESCRIPTION REFILL
            {
                "id": "r009", "intent": "prescription", "active": True,
                "keywords": ["prescription", "refill", "medication", "medicine", "pills", "drugs", "pharmacy", "rx", "medicine refill"],
                "patterns": [r"(refill|renew).*(prescription|medication|medicine)", r"prescription.*(refill|renewal)"],
                "response": "💊 **Prescription Refill Options:**\n\n**Online Portal (Fastest — 24/7):**\n1. Log in at **myhealth.medicare-clinic.com**\n2. Click *Prescriptions* → *Request Refill*\n3. Select medication and pharmacy\n4. Allow **2–3 business days**\n\n**Mobile App:**\nDownload *MediCare App* and request in 30 seconds!\n\n**By Phone:**\n📞 Call **1-800-RX-REFILL** (Mon–Fri 8am–6pm)\n\n**At Pharmacy:**\nPresent your Rx number at any partnered pharmacy.\n\n⚠️ *Controlled substances require an in-person visit.*",
                "quick_replies": ["Find pharmacy", "Track my prescription", "Speak to pharmacist"]
            },
            # TELEHEALTH
            {
                "id": "r010", "intent": "telehealth", "active": True,
                "keywords": ["telehealth", "telemedicine", "online", "virtual", "video", "remote", "video call", "online consultation"],
                "patterns": [r"(virtual|online|video|remote).*(consult|appointment|visit|doctor)", r"telehealth|telemedicine"],
                "response": "💻 **Telehealth Virtual Consultations Available!**\n\nSee a doctor from the comfort of your home!\n\n**Best for:**\n• Cold, flu, and fever\n• Rashes and skin conditions\n• Mental health check-ins\n• Follow-up appointments\n• Prescription renewals\n• Lab result reviews\n\n**How it works:**\n1. Book online at **telehealth.medicare-clinic.com**\n2. Receive a secure video link by email\n3. Join the call at your scheduled time\n4. Receive e-prescription if needed\n\n**Cost:** $45 flat fee (most insurance covers it)\n**Wait time:** Usually under 15 minutes!",
                "quick_replies": ["Book telehealth now", "Is my issue suitable?", "Telehealth cost", "Download app"]
            },
            # COVID / TESTING
            {
                "id": "r011", "intent": "covid_testing", "active": True,
                "keywords": ["covid", "corona", "coronavirus", "pcr", "rapid test", "test positive", "vaccine", "booster"],
                "patterns": [r"covid.*(test|positive|negative|vaccine)", r"(pcr|rapid|antigen).*(test)"],
                "response": "🦠 **COVID-19 Services:**\n\n**Testing Available:**\n• PCR Test — Results in 24–48 hours ($75)\n• Rapid Antigen — Results in 15 min ($40)\n• At-Home Test Kits — Available at reception\n\n**Vaccination & Boosters:**\n• Walk-in vaccinations: Mon–Sat 9am–4pm\n• All approved vaccines available\n• Free for all patients\n\n**If You Test Positive:**\n• Isolate immediately\n• Call our COVID hotline: **1-800-COV-HELP**\n• Telehealth consultation available\n\n**Booking:** covidtest.medicare-clinic.com",
                "quick_replies": ["Book COVID test", "Vaccination appointment", "COVID symptoms", "Telehealth if positive"]
            },
            # MENTAL HEALTH
            {
                "id": "r012", "intent": "mental_health", "active": True,
                "keywords": ["mental health", "anxiety", "depression", "stress", "therapy", "counseling", "psychiatry", "psychologist", "mental", "emotional"],
                "patterns": [r"(mental|emotional).*(health|support|help)", r"(anxiety|depression|stress|therapy)"],
                "response": "🧠 **Mental Health Services:**\n\nYour mental health matters. We offer:\n\n**Individual Therapy**\n• Cognitive Behavioral Therapy (CBT)\n• Trauma-focused therapy\n• Grief counseling\n\n**Psychiatric Services**\n• Medication management\n• ADHD assessment & treatment\n\n**Group Sessions**\n• Anxiety support group (Wednesdays 6pm)\n• Depression support group (Fridays 5pm)\n\n**Crisis Support:** Call **988** (Suicide & Crisis Lifeline)\n\n**First Appointment:** Usually within 5–7 business days\n\n💙 *Seeking help is a sign of strength.*",
                "quick_replies": ["Book therapy session", "Psychiatry appointment", "Crisis resources", "Online therapy"]
            },
            # PAIN / SYMPTOMS
            {
                "id": "r013", "intent": "symptoms_general", "active": True,
                "keywords": ["pain", "ache", "hurts", "suffering", "symptom", "feeling sick", "not feeling well", "unwell", "dizzy", "headache", "nausea"],
                "patterns": [r"(i feel|feeling|i have|i'm having).*(pain|sick|bad|unwell|dizzy)"],
                "response": "🩺 I'm sorry you're not feeling well. While I can't diagnose conditions, here's guidance:\n\n**Seek immediate care if you have:**\n• Chest pain or shortness of breath 🚨\n• Sudden severe headache\n• High fever (above 103°F/39.4°C)\n• Confusion or loss of consciousness\n\n**Schedule same-day appointment for:**\n• Moderate pain or fever\n• Worsening symptoms\n• New or unusual symptoms\n\n**Monitor at home:**\n• Mild cold or flu symptoms\n• Minor aches\n\n⚠️ *This is general guidance, not medical advice. Please consult a doctor for proper diagnosis.*",
                "quick_replies": ["Book urgent appointment", "Emergency guidance", "Telehealth consult", "Find urgent care"]
            },
            # LAB RESULTS
            {
                "id": "r014", "intent": "lab_results", "active": True,
                "keywords": ["lab", "results", "test results", "blood test", "lab work", "report", "findings", "pathology"],
                "patterns": [r"(lab|test|blood).*(result|report|finding)", r"where.*(result|report)"],
                "response": "🔬 **Lab Results Information:**\n\n**How to Access Results:**\n\n📱 **Patient Portal (Fastest):**\nLog in at myhealth.medicare-clinic.com\nResults appear in *My Health* → *Lab Results*\n\n📧 **Email Notification:**\nYou'll get an email when results are ready\n\n⏱️ **Typical Turnaround:**\n• Blood panel — 1–2 business days\n• Culture/Microbiology — 3–5 days\n• Pathology/Biopsy — 5–10 days\n• Imaging (X-ray, MRI) — 24–48 hours\n\n📞 **Questions about results?**\nSpeak to your doctor via secure portal message or call reception.",
                "quick_replies": ["Access patient portal", "Contact my doctor", "Understand my results", "Book follow-up"]
            },
            # BILLING
            {
                "id": "r015", "intent": "billing", "active": True,
                "keywords": ["bill", "billing", "payment", "cost", "price", "fee", "invoice", "pay", "charge", "statement"],
                "patterns": [r"(how much|cost|price|fee).*(appointment|visit|test)", r"(pay|payment|billing|bill)"],
                "response": "💰 **Billing & Payment Information:**\n\n**Consultation Fees:**\n• General Consultation: $120–$200\n• Specialist Visit: $200–$450\n• Telehealth: $45 flat fee\n• Emergency: Variable (insurance dependent)\n\n**Payment Methods:**\n✅ All major credit/debit cards\n✅ Health Savings Account (HSA)\n✅ Payment plans available\n✅ Online bill pay via portal\n\n**For Billing Questions:**\n📞 Billing dept: **1-800-BILL-MED** (Mon–Fri 8am–5pm)\n📧 billing@medicare-clinic.com\n\n💙 Financial hardship assistance available.",
                "quick_replies": ["Pay my bill", "Insurance coverage", "Financial assistance", "Payment plan"]
            },
            # PEDIATRICS
            {
                "id": "r016", "intent": "pediatrics", "active": True,
                "keywords": ["child", "children", "kids", "baby", "infant", "pediatric", "toddler", "pediatrician", "newborn", "vaccination child"],
                "patterns": [r"(my child|my baby|my kid|for children|pediatric)", r"child.*(appointment|doctor|sick|vaccination)"],
                "response": "👶 **Pediatric Services at MediCare:**\n\n**Services for Ages 0–18:**\n• Newborn care & NICU support\n• Well-child visits & growth tracking\n• Childhood vaccinations\n• School & sports physicals\n• Pediatric urgent care\n• Child nutrition counseling\n• Developmental assessments (autism, ADHD)\n\n**Our Pediatric Team:**\n👩‍⚕️ Dr. Lisa Park — General Pediatrics\n👨‍⚕️ Dr. Alex Torres — Pediatric Neurology\n\n**Vaccination Schedule:**\nWe follow the CDC recommended schedule.\n\nBring immunization records to all visits!",
                "quick_replies": ["Book pediatric visit", "Vaccination schedule", "Well-child check", "Sick child appointment"]
            },
            # VACCINATION / IMMUNIZATION
            {
                "id": "r017", "intent": "vaccination", "active": True,
                "keywords": ["vaccine", "vaccination", "immunization", "flu shot", "booster", "shot", "jab", "immunize"],
                "patterns": [r"(vaccine|vaccination|flu shot|immunization|booster)"],
                "response": "💉 **Vaccination Services:**\n\n**Available Vaccines:**\n• Influenza (Flu) — Available Sept–March\n• COVID-19 & Booster shots\n• Shingles (Shingrix)\n• Pneumonia (Pneumovax)\n• Travel vaccines (Typhoid, Hep A/B, Yellow Fever)\n• HPV Vaccine\n• Tetanus/Tdap booster\n• RSV Vaccine (adults 60+)\n\n**Walk-in Vaccinations:**\nMon–Sat 9:00 AM – 4:00 PM (No appointment needed!)\n\n**Cost:**\n• Most covered 100% by insurance\n• Uninsured: $25–$85 depending on vaccine\n\nBring your vaccination record if available!",
                "quick_replies": ["Flu shot info", "Travel vaccines", "COVID vaccine", "Check my records"]
            },
            # RADIOLOGY / IMAGING
            {
                "id": "r018", "intent": "radiology", "active": True,
                "keywords": ["xray", "x-ray", "mri", "scan", "ultrasound", "ct scan", "imaging", "radiology", "mammogram"],
                "patterns": [r"(x.?ray|mri|ct scan|ultrasound|mammogram|imaging)"],
                "response": "🩻 **Medical Imaging & Radiology:**\n\n**Services Available:**\n| Scan | Prep Needed | Duration |\n|------|-------------|----------|\n| X-Ray | None | 15 min |\n| MRI | Remove metal items | 30–60 min |\n| CT Scan | Fasting may be req. | 10–30 min |\n| Ultrasound | Varies | 20–45 min |\n| Mammogram | No deodorant | 30 min |\n\n**Booking:** Referral from your doctor required for MRI & CT.\n\n**Radiology Center:**\nGround floor, Building B\nOpen: Mon–Fri 7am–7pm, Sat 8am–3pm\n\n📞 **Direct line:** 1-800-RAD-BOOK",
                "quick_replies": ["Book X-ray", "Book MRI", "Need a referral", "Imaging results"]
            },
            # SURGERY
            {
                "id": "r019", "intent": "surgery", "active": True,
                "keywords": ["surgery", "surgical", "operation", "procedure", "operation", "hospital stay", "pre-op", "post-op", "anesthesia"],
                "patterns": [r"(surgery|surgical|operation|procedure|pre-op|post-op)"],
                "response": "🏥 **Surgical Services:**\n\n**Our Surgical Specialties:**\n• General Surgery (gallbladder, appendix, hernia)\n• Orthopedic Surgery (joint replacement, fractures)\n• Cardiac Surgery (bypass, valve repair)\n• Laparoscopic & Robotic Surgery\n• Day Surgery (go home same day)\n\n**Pre-Surgery Requirements:**\n1. Pre-operative consultation\n2. Lab work & ECG\n3. Anesthesia assessment\n4. Stop eating 8 hours before surgery\n5. Arrange transportation home\n\n**Recovery Support:**\n• Post-op care team\n• Physical therapy referrals\n• Home health aide options\n\n📞 Surgical scheduling: **1-800-SURG-OPT**",
                "quick_replies": ["Pre-op checklist", "Recovery information", "Contact surgeon's office", "Insurance for surgery"]
            },
            # MATERNITY
            {
                "id": "r020", "intent": "maternity", "active": True,
                "keywords": ["pregnant", "pregnancy", "maternity", "prenatal", "antenatal", "baby", "obstetrician", "ob-gyn", "gynecology", "delivery"],
                "patterns": [r"(pregnant|pregnancy|prenatal|maternity|ob.?gyn|delivery|birth)"],
                "response": "🤰 **Maternity & OB-GYN Services:**\n\n**Prenatal Care Program:**\n• First trimester: Monthly visits\n• Second trimester: Every 2–3 weeks\n• Third trimester: Weekly visits\n\n**Our Services:**\n• OB-GYN consultations\n• Ultrasounds & fetal monitoring\n• Childbirth classes\n• Labor & delivery support\n• Postpartum care\n• Lactation consulting\n• High-risk pregnancy care\n\n**Your OB-GYN Team:**\n👩‍⚕️ Dr. Emma Rodriguez — OB/GYN\n👩‍⚕️ Dr. Sarah Kim — Maternal-Fetal Medicine\n\n🌸 Congratulations on your pregnancy journey!",
                "quick_replies": ["Book prenatal visit", "Childbirth classes", "OB-GYN consultation", "High-risk pregnancy"]
            },
            # PHYSICAL THERAPY
            {
                "id": "r021", "intent": "physical_therapy", "active": True,
                "keywords": ["physical therapy", "physiotherapy", "rehab", "rehabilitation", "sports injury", "exercise therapy", "physio"],
                "patterns": [r"(physical therapy|physiotherapy|physio|rehab|rehabilitation)"],
                "response": "🏃 **Physical Therapy & Rehabilitation:**\n\n**We Treat:**\n• Sports injuries & sprains\n• Post-surgical rehabilitation\n• Back and neck pain\n• Arthritis management\n• Balance & fall prevention\n• Stroke rehabilitation\n• Pediatric therapy\n\n**Treatment Approaches:**\n• Manual therapy & massage\n• Exercise prescription\n• Ultrasound & electrical stimulation\n• Heat & cold therapy\n• Aquatic therapy (pool available)\n\n**Hours:** Mon–Fri 7am–7pm, Sat 8am–2pm\n\n**Referral:** Doctor's referral preferred but not always required.\n\n📞 Book: **1-800-PHYSIO-1**",
                "quick_replies": ["Book PT session", "Do I need a referral?", "Sports injury", "Back pain treatment"]
            },
            # DENTAL
            {
                "id": "r022", "intent": "dental", "active": True,
                "keywords": ["dental", "dentist", "teeth", "tooth", "oral", "cleaning", "cavity", "filling", "braces", "toothache"],
                "patterns": [r"(dental|dentist|tooth|teeth|oral health|cavity|filling|braces)"],
                "response": "🦷 **Dental Services at MediCare:**\n\n**General Dentistry:**\n• Routine cleanings & exams\n• X-rays & diagnostics\n• Fillings & crowns\n• Tooth extractions\n• Root canals\n\n**Cosmetic Dentistry:**\n• Teeth whitening ($299)\n• Veneers & bonding\n• Smile makeovers\n\n**Orthodontics:**\n• Traditional braces\n• Clear aligners (Invisalign partner)\n\n**Emergency Dental:**\n• Same-day appointments for toothaches\n\n**Dental Team:**\n👨‍⚕️ Dr. Kevin Moore — General Dentist\n👩‍⚕️ Dr. Jane Lee — Orthodontist\n\nMost dental insurance accepted!",
                "quick_replies": ["Book dental cleaning", "Toothache emergency", "Teeth whitening", "Orthodontics consultation"]
            },
            # DERMATOLOGY
            {
                "id": "r023", "intent": "dermatology", "active": True,
                "keywords": ["skin", "dermatology", "dermatologist", "rash", "acne", "eczema", "psoriasis", "mole", "skin cancer"],
                "patterns": [r"(skin|dermatology|rash|acne|eczema|mole|dermatologist)"],
                "response": "✨ **Dermatology Services:**\n\n**Medical Dermatology:**\n• Acne treatment (teen & adult)\n• Eczema & psoriasis management\n• Rash diagnosis & treatment\n• Skin cancer screening\n• Mole & lesion removal\n• Fungal infection treatment\n\n**Cosmetic Dermatology:**\n• Botox & fillers\n• Chemical peels\n• Laser skin resurfacing\n• Microneedling\n\n**Annual Skin Cancer Screening:**\nRecommended for everyone over 40 or those with high sun exposure.\n\n**Doctor:** Dr. Michelle Lee, Board-certified Dermatologist\n\n**Wait times:** 1–2 weeks for routine; same week for urgent concerns.",
                "quick_replies": ["Book skin check", "Acne treatment", "Mole removal", "Cosmetic consult"]
            },
            # CARDIOLOGY
            {
                "id": "r024", "intent": "cardiology", "active": True,
                "keywords": ["heart", "cardiology", "cardiologist", "cardiac", "ecg", "ekg", "electrocardiogram", "cholesterol", "blood pressure", "hypertension", "arrhythmia"],
                "patterns": [r"(heart|cardiac|cardiology|ecg|ekg|blood pressure|cholesterol)"],
                "response": "💓 **Cardiology Services:**\n\n**Conditions We Treat:**\n• High blood pressure (hypertension)\n• Coronary artery disease\n• Heart failure\n• Arrhythmias (irregular heartbeat)\n• High cholesterol\n• Chest pain evaluation\n\n**Diagnostic Tests:**\n• ECG / EKG (same day)\n• Echocardiogram (ultrasound of heart)\n• Stress test / Treadmill test\n• Holter monitor (24-hour ECG)\n• Cardiac catheterization\n\n**Our Cardiologist:**\n👩‍⚕️ Dr. Sarah Chen — Board-certified Cardiologist\nAvailable: Mon, Wed, Fri\n\n❤️ **Heart Health Tip:** Regular check-ups save lives!",
                "quick_replies": ["Book cardiology visit", "ECG appointment", "Heart symptoms", "Blood pressure check"]
            },
            # NEUROLOGY
            {
                "id": "r025", "intent": "neurology", "active": True,
                "keywords": ["neurology", "neurologist", "brain", "nerve", "migraine", "seizure", "stroke", "parkinson", "alzheimer", "ms", "multiple sclerosis"],
                "patterns": [r"(neurology|brain|nerve|migraine|seizure|stroke|parkinson|neurologist)"],
                "response": "🧠 **Neurology Services:**\n\n**Conditions Treated:**\n• Migraines & chronic headaches\n• Epilepsy & seizures\n• Stroke prevention & recovery\n• Parkinson's disease\n• Alzheimer's & dementia\n• Multiple sclerosis (MS)\n• Peripheral neuropathy\n• Sleep disorders\n\n**Diagnostic Services:**\n• EEG (brain wave test)\n• MRI/CT neuroimaging\n• Nerve conduction studies\n• Lumbar puncture (if needed)\n\n**Neurologist:**\n👩‍⚕️ Dr. Maria Santos, MD, PhD\nAvailable: Mon, Tue, Wed\n\nReferral from GP recommended for first visit.",
                "quick_replies": ["Neurology appointment", "Migraine treatment", "Stroke risk assessment", "Memory concerns"]
            },
            # PATIENT PORTAL
            {
                "id": "r026", "intent": "patient_portal", "active": True,
                "keywords": ["patient portal", "online account", "login", "register", "account", "portal", "sign up", "sign in", "my health"],
                "patterns": [r"(patient portal|online account|login|sign.?in|sign.?up)"],
                "response": "🖥️ **Patient Portal — myhealth.medicare-clinic.com**\n\n**What you can do:**\n✅ View appointments & schedule new ones\n✅ Access lab results & test reports\n✅ Request prescription refills\n✅ Secure message your doctor\n✅ Pay bills online\n✅ Update personal information\n✅ View vaccination history\n\n**Getting Started:**\n1. Visit **myhealth.medicare-clinic.com**\n2. Click *Register* with your date of birth & patient ID\n3. Verify your email\n4. Set your password\n\n**Help:** portal-support@medicare-clinic.com\n📞 Tech support: **1-800-PORTAL-1**",
                "quick_replies": ["Register now", "I forgot my password", "App download", "Portal features"]
            },
            # REFERRALS
            {
                "id": "r027", "intent": "referral", "active": True,
                "keywords": ["referral", "refer", "specialist referral", "see specialist", "get referred"],
                "patterns": [r"(referral|refer me|see a specialist|get a referral)"],
                "response": "📋 **Medical Referrals:**\n\n**How to Get a Referral:**\n1. See your Primary Care Physician (PCP) first\n2. Discuss your condition and need for specialist care\n3. Doctor submits referral electronically\n4. You receive referral confirmation via email\n5. Call the specialist to book your appointment\n\n**Typical Wait Times:**\n• Urgent referral: 1–3 business days\n• Routine referral: 5–10 business days\n\n**Self-Referral Specialists:**\n(No referral needed)\n• Dermatology\n• Optometry\n• OB/GYN\n• Mental Health\n\n**Questions?** Contact referral coordinator at **1-800-REFER-1**",
                "quick_replies": ["Book PCP visit", "Check referral status", "Self-referral specialists", "Urgent referral"]
            },
            # BLOOD PRESSURE / HYPERTENSION
            {
                "id": "r028", "intent": "blood_pressure", "active": True,
                "keywords": ["blood pressure", "hypertension", "high bp", "low bp", "hypotension", "bp check", "pressure"],
                "patterns": [r"blood pressure|hypertension|high bp|hypotension"],
                "response": "🩺 **Blood Pressure Information:**\n\n**Normal Ranges:**\n| Status | Reading |\n|--------|---------|\n| Normal | Below 120/80 |\n| Elevated | 120–129/under 80 |\n| High (Stage 1) | 130–139/80–89 |\n| High (Stage 2) | 140+/90+ |\n| Crisis | Above 180/120 🚨 |\n\n**Free BP Checks Available:**\nMon–Fri 8am–4pm (walk-in, no appointment)\nLocation: Nursing Station, Ground Floor\n\n**Managing High BP:**\n• Reduce sodium intake\n• Regular exercise\n• Limit alcohol\n• Medication if prescribed\n\n📞 For health concerns: Call your doctor or book a visit.",
                "quick_replies": ["Book BP check", "Hypertension doctor", "Medication questions", "Heart health tips"]
            },
            # DIABETES
            {
                "id": "r029", "intent": "diabetes", "active": True,
                "keywords": ["diabetes", "diabetic", "blood sugar", "glucose", "insulin", "a1c", "type 1", "type 2", "prediabetes"],
                "patterns": [r"(diabetes|diabetic|blood sugar|glucose|insulin|a1c|prediabetes)"],
                "response": "🍎 **Diabetes Care Services:**\n\n**Our Diabetes Program Includes:**\n• HbA1c blood testing\n• Blood glucose monitoring\n• Insulin management\n• Nutritional counseling\n• Foot care examinations\n• Eye screening (diabetic retinopathy)\n• Kidney function monitoring\n\n**Diabetes Educators:**\nOur certified educators offer:\n• 1-on-1 coaching sessions\n• Group diabetes workshops\n• Meal planning support\n• Exercise guidance\n\n**Testing Schedule Reminder:**\n• HbA1c: Every 3–6 months\n• Eye exam: Annually\n• Foot exam: Each visit\n\n📞 Diabetes clinic: **1-800-DIAB-CARE**",
                "quick_replies": ["Book diabetes check", "Nutritionist appointment", "Medication questions", "Blood sugar monitoring"]
            },
            # ORTHOPEDICS
            {
                "id": "r030", "intent": "orthopedics", "active": True,
                "keywords": ["orthopedic", "orthopaedic", "bone", "joint", "knee", "hip", "shoulder", "fracture", "broken", "arthritis", "spine", "back pain"],
                "patterns": [r"(orthopedic|bone|joint|knee|hip|fracture|broken bone|arthritis|spine)"],
                "response": "🦴 **Orthopedic Services:**\n\n**Conditions Treated:**\n• Fractures & broken bones\n• Joint pain (knee, hip, shoulder, wrist)\n• Arthritis & osteoporosis\n• Sports injuries (ACL, meniscus)\n• Spine conditions & back pain\n• Carpal tunnel syndrome\n• Tendon & ligament injuries\n\n**Procedures Available:**\n• Joint replacement (knee & hip)\n• Arthroscopic surgery\n• Bone density scanning (DEXA)\n• Casting & splinting\n• Cortisone injections\n\n**Our Orthopedic Specialist:**\n👨‍⚕️ Dr. James Patel, MD\nAvailable: Tue & Thu\n\n🏃 **Sports Medicine** also available!",
                "quick_replies": ["Book orthopedic visit", "Joint pain assessment", "Sports injury", "Post-surgery rehab"]
            },
            # WAIT TIMES
            {
                "id": "r031", "intent": "wait_times", "active": True,
                "keywords": ["wait", "waiting", "how long", "queue", "busy", "crowded", "wait time", "appointment waiting"],
                "patterns": [r"how long.*(wait|appointment|see a doctor)", r"wait.*(time|long|queue)"],
                "response": "⏱️ **Current Wait Times:**\n\n**Emergency Department:** ~45 minutes (triage-based)\n**Urgent Care:** ~20–30 minutes\n**General Clinic:** ~10–15 minutes (by appointment)\n**Telehealth:** Under 15 minutes\n\n**Tips to Reduce Your Wait:**\n• Book appointments online in advance\n• Arrive 10 minutes early with documents ready\n• Use telehealth for minor issues\n• Complete pre-visit forms online\n• Off-peak hours: Before 10am or after 3pm\n\n**Real-Time Updates:**\nDownload the MediCare app for live wait time updates!\n\n📱 Available on iOS and Android.",
                "quick_replies": ["Book appointment to skip wait", "Telehealth now", "Urgent care walk-in", "Download app"]
            },
            # PARKING
            {
                "id": "r032", "intent": "parking", "active": True,
                "keywords": ["parking", "park", "car", "disabled parking", "handicap", "free parking", "where to park"],
                "patterns": [r"(parking|where to park|car park|disabled parking)"],
                "response": "🅿️ **Parking Information:**\n\n**Free Patient Parking:**\n• Lot A — Main building (200 spaces)\n• Lot B — North entrance (150 spaces)\n• Open 24/7 for patients\n\n**Accessible Parking:**\n• 20 designated disability spaces near main entrance\n• Valid disability placard required\n\n**Valet Parking (Main Campus):**\n• Mon–Fri 8am–6pm\n• $5 flat fee\n• Drop-off at main entrance\n\n**Important:**\n• Display your parking permit (given at reception)\n• Maximum 4-hour free parking for non-patients\n\n**Overflow:** Street parking available on Healthcare Blvd (metered).",
                "quick_replies": ["Get directions", "Accessible services", "Contact reception"]
            },
            # MEDICAL RECORDS
            {
                "id": "r033", "intent": "medical_records", "active": True,
                "keywords": ["medical records", "health records", "records request", "my records", "transfer records", "get my records", "health information"],
                "patterns": [r"(medical|health).*(records|history|information)", r"request.*(records|history)"],
                "response": "📂 **Medical Records & Health Information:**\n\n**Requesting Your Records:**\n\n**Online (Fastest):**\nLog into your patient portal → My Health → Request Records\n\n**By Mail/Fax:**\nComplete the Records Release Form\nFax to: (555) 234-5678\nMail: MedRecords Dept, 123 Healthcare Blvd\n\n**In Person:**\nMedical Records Office, Room 102\nMon–Fri 9am–5pm (bring photo ID)\n\n**Processing Time:**\n• Electronic records: 1–3 business days\n• Physical copies: 5–7 business days\n\n**Fees:**\n• Electronic: Free\n• Paper copies: $0.25/page\n• Rush requests: $25 extra",
                "quick_replies": ["Request records online", "Transfer to another doctor", "Download my records", "Records privacy"]
            },
            # NUTRITION
            {
                "id": "r034", "intent": "nutrition", "active": True,
                "keywords": ["nutrition", "diet", "dietitian", "nutritionist", "weight loss", "weight", "meal plan", "healthy eating", "obesity", "bmi"],
                "patterns": [r"(nutrition|diet|dietitian|nutritionist|weight loss|meal plan|bmi|obesity)"],
                "response": "🥗 **Nutrition & Dietary Services:**\n\n**Our Registered Dietitians Help With:**\n• Weight management programs\n• Diabetic meal planning\n• Heart-healthy diets\n• Food allergy & intolerance guidance\n• Sports nutrition\n• Eating disorder recovery support\n• Pediatric nutrition\n• Pre/post-surgery nutrition\n\n**How to Book:**\n• Referral from your doctor (preferred)\n• Self-refer for general wellness\n\n**Nutrition Workshops:**\n🗓️ Healthy Cooking Demo — 1st Saturday each month\n🗓️ Diabetes Nutrition Class — Every Wednesday 4pm\n\n📞 Nutrition clinic: **1-800-NUTR-HELP**",
                "quick_replies": ["Book nutrition consult", "Weight management", "Diabetic diet plan", "Sports nutrition"]
            },
            # OPHTHALMOLOGY / EYE
            {
                "id": "r035", "intent": "ophthalmology", "active": True,
                "keywords": ["eye", "vision", "ophthalmology", "optometry", "glasses", "contact lens", "eye exam", "cataract", "glaucoma", "laser eye"],
                "patterns": [r"(eye|vision|ophthalmology|optometry|cataract|glaucoma|laser eye)"],
                "response": "👁️ **Eye Care Services:**\n\n**General Optometry:**\n• Comprehensive eye exams\n• Glasses & contact lens prescriptions\n• Vision correction assessments\n\n**Medical Ophthalmology:**\n• Cataract diagnosis & surgery\n• Glaucoma screening & treatment\n• Macular degeneration care\n• Diabetic eye disease\n• Retinal conditions\n\n**Laser Eye Surgery:**\n• LASIK consultations\n• PRK evaluations\n\n**Annual Eye Exams Recommended For:**\n• Adults over 40\n• Diabetic patients\n• Anyone with glasses/contacts\n\n👓 Prescription glasses available in our on-site optical shop!",
                "quick_replies": ["Book eye exam", "Cataract consultation", "Contact lens fitting", "LASIK consultation"]
            },
            # ENT
            {
                "id": "r036", "intent": "ent", "active": True,
                "keywords": ["ear", "nose", "throat", "ent", "hearing", "tonsils", "sinusitis", "sinus", "otolaryngology", "hearing loss"],
                "patterns": [r"(ear|nose|throat|ent|hearing|tonsils|sinusitis|sinus)"],
                "response": "👂 **ENT — Ear, Nose & Throat Services:**\n\n**Conditions Treated:**\n• Hearing loss & tinnitus\n• Ear infections & ear tubes\n• Sinusitis & nasal polyps\n• Tonsillitis & adenoid problems\n• Voice & swallowing disorders\n• Sleep apnea & snoring\n• Head & neck conditions\n• Vertigo & balance disorders\n\n**Procedures:**\n• Audiometry (hearing test)\n• Endoscopy\n• Tonsillectomy\n• Sinus surgery (FESS)\n• Hearing aid fitting\n\n**Available:** Tue, Thu & Fri by appointment\n\nReferral from GP is preferred but not mandatory.",
                "quick_replies": ["Book ENT appointment", "Hearing test", "Sinus treatment", "Sleep apnea assessment"]
            },
            # UROLOGY
            {
                "id": "r037", "intent": "urology", "active": True,
                "keywords": ["urology", "urologist", "bladder", "kidney", "prostate", "urinary", "uti", "incontinence", "kidney stone"],
                "patterns": [r"(urology|bladder|kidney|prostate|urinary|uti|incontinence|kidney stone)"],
                "response": "🩺 **Urology Services:**\n\n**Conditions We Treat:**\n• Kidney stones\n• Urinary tract infections (UTI)\n• Benign prostatic hyperplasia (BPH)\n• Prostate cancer screening\n• Bladder incontinence\n• Kidney disease\n• Erectile dysfunction\n• Infertility (male)\n\n**Prostate Cancer Screening:**\nPSA test recommended for men over 50 (or 45 with family history).\n\n**UTI Fast Track:**\nSame-day telehealth appointment available for uncomplicated UTIs!\n\n📞 Urology department: **1-800-URO-CARE**\n\nReferral recommended for complex conditions.",
                "quick_replies": ["Urology appointment", "UTI telehealth", "Prostate screening", "Kidney stone treatment"]
            },
            # ENDOCRINOLOGY
            {
                "id": "r038", "intent": "endocrinology", "active": True,
                "keywords": ["thyroid", "hormone", "endocrine", "endocrinology", "diabetes type 1", "adrenal", "pituitary", "testosterone", "estrogen", "menopause"],
                "patterns": [r"(thyroid|hormone|endocrine|endocrinology|menopause|testosterone)"],
                "response": "⚗️ **Endocrinology & Hormone Health:**\n\n**Conditions Treated:**\n• Thyroid disorders (hypo/hyperthyroidism)\n• Type 1 & Type 2 Diabetes\n• Adrenal disorders (Cushing's, Addison's)\n• Polycystic Ovary Syndrome (PCOS)\n• Menopause & hormone therapy\n• Testosterone therapy\n• Osteoporosis\n• Growth disorders\n\n**Diagnostic Tests:**\n• Thyroid panel (TSH, T3, T4)\n• Hormone level blood tests\n• Bone density (DEXA scan)\n• Glucose tolerance test\n\n**Endocrinologist:**\n👩‍⚕️ Dr. Rachel Nguyen — Available Wed & Fri\n\nReferral from PCP required.",
                "quick_replies": ["Thyroid test", "PCOS consultation", "Hormone therapy", "Book endocrinology"]
            },
            # RHEUMATOLOGY
            {
                "id": "r039", "intent": "rheumatology", "active": True,
                "keywords": ["rheumatology", "rheumatoid", "lupus", "fibromyalgia", "gout", "autoimmune", "inflammation", "joint swelling"],
                "patterns": [r"(rheumatology|rheumatoid|lupus|fibromyalgia|gout|autoimmune)"],
                "response": "🔬 **Rheumatology Services:**\n\n**Autoimmune & Inflammatory Conditions:**\n• Rheumatoid Arthritis (RA)\n• Lupus (SLE)\n• Psoriatic Arthritis\n• Gout & pseudogout\n• Fibromyalgia\n• Sjögren's syndrome\n• Vasculitis\n• Ankylosing spondylitis\n\n**Treatment Options:**\n• Disease-modifying drugs (DMARDs)\n• Biologics & targeted therapies\n• Corticosteroid injections\n• Infusion therapy on-site\n• Physical & occupational therapy\n\n**Diagnosis Tools:**\n• Autoimmune antibody panels\n• Joint fluid analysis\n• Imaging (MRI, ultrasound)\n\n📞 Rheumatology: **1-800-RHEUM-1**",
                "quick_replies": ["Rheumatology appointment", "RA treatment", "Autoimmune testing", "Infusion therapy"]
            },
            # ALLERGY
            {
                "id": "r040", "intent": "allergy", "active": True,
                "keywords": ["allergy", "allergic", "allergist", "anaphylaxis", "epipen", "asthma", "pollen", "food allergy", "hay fever", "hives"],
                "patterns": [r"(allergy|allergic|anaphylaxis|asthma|pollen|hay fever|hives)"],
                "response": "🌿 **Allergy & Immunology Services:**\n\n**We Test & Treat:**\n• Seasonal allergies (pollen, mold, dust)\n• Food allergies (peanut, shellfish, dairy)\n• Drug allergies\n• Insect sting allergies\n• Pet allergies\n• Asthma & chronic cough\n• Hives & eczema\n• Anaphylaxis management\n\n**Allergy Testing:**\n• Skin prick test (30 min)\n• Blood IgE testing\n• Patch testing for contact allergies\n\n**Immunotherapy (Allergy Shots):**\nLong-term desensitization available!\n\n🚨 **Emergency:** If having anaphylaxis, call 911 immediately!\n\n📞 Allergy clinic: **1-800-ALLERGY**",
                "quick_replies": ["Allergy testing", "Asthma consultation", "Food allergy", "Immunotherapy info"]
            },
            # OCCUPATIONAL HEALTH
            {
                "id": "r041", "intent": "occupational_health", "active": True,
                "keywords": ["work", "workplace", "occupational", "work injury", "employment", "drug test", "pre employment", "workers comp", "work physical"],
                "patterns": [r"(work.*(injury|physical|related)|occupational|workers comp|pre.?employment)"],
                "response": "💼 **Occupational Health Services:**\n\n**Employer & Employee Services:**\n• Pre-employment physicals\n• Drug & alcohol testing (DOT & non-DOT)\n• Workplace injury treatment\n• Workers' compensation cases\n• Fit-for-duty evaluations\n• OSHA compliance support\n• Respiratory fit testing\n• Vision & hearing screenings\n\n**Work Injury Protocol:**\n1. Report injury to your employer\n2. Visit our occupational health clinic\n3. We coordinate with your employer & insurer\n\n**Corporate Health Programs:**\nWe partner with over 200 local businesses!\n\n📞 Occupational Health: **1-800-OCC-HLTH**\nOpen: Mon–Fri 7am–6pm",
                "quick_replies": ["Work injury treatment", "Pre-employment physical", "Drug testing", "Corporate partnership"]
            },
            # SLEEP DISORDERS
            {
                "id": "r042", "intent": "sleep", "active": True,
                "keywords": ["sleep", "insomnia", "sleep apnea", "snoring", "tired", "fatigue", "cpap", "sleep study", "drowsy"],
                "patterns": [r"(sleep apnea|insomnia|snoring|cpap|sleep study|sleep disorder)"],
                "response": "😴 **Sleep Medicine Services:**\n\n**Sleep Disorders We Treat:**\n• Obstructive Sleep Apnea (OSA)\n• Insomnia (chronic & acute)\n• Narcolepsy\n• Restless leg syndrome\n• Sleepwalking / parasomnias\n• Shift work sleep disorder\n• Hypersomnia\n\n**Sleep Study (Polysomnography):**\nOvernight study in our comfortable sleep lab or at-home test kit available!\n\n**CPAP Services:**\n• CPAP fitting & training\n• Equipment sales & support\n• Mask replacement program\n\n**Sleep Hygiene Tips:**\n• Keep consistent sleep schedule\n• Avoid screens 1 hour before bed\n• Cool, dark room environment\n\n📞 Sleep clinic: **1-800-SLEEP-ZZ**",
                "quick_replies": ["Book sleep study", "CPAP consultation", "Insomnia treatment", "Sleep apnea symptoms"]
            },
            # GASTROENTEROLOGY
            {
                "id": "r043", "intent": "gastroenterology", "active": True,
                "keywords": ["gastro", "stomach", "digestive", "colonoscopy", "endoscopy", "ibs", "crohn", "colitis", "bowel", "acid reflux", "gerd", "liver"],
                "patterns": [r"(gastro|stomach|colonoscopy|endoscopy|ibs|crohn|colitis|acid reflux|gerd|liver)"],
                "response": "🫁 **Gastroenterology (GI) Services:**\n\n**Conditions Treated:**\n• Acid reflux / GERD\n• Irritable Bowel Syndrome (IBS)\n• Crohn's disease & ulcerative colitis\n• Celiac disease\n• Liver disease (hepatitis, cirrhosis)\n• Colorectal cancer screening\n• Peptic ulcers\n\n**Procedures:**\n• Colonoscopy (colon cancer screening)\n• Upper endoscopy (EGD)\n• ERCP (bile duct procedure)\n• Capsule endoscopy\n• Liver biopsy\n\n**Colon Cancer Screening:**\nRecommended starting at age 45!\nSchedule your colonoscopy today.\n\n📞 GI department: **1-800-GI-CARE**",
                "quick_replies": ["Colonoscopy booking", "GI appointment", "Acid reflux help", "Liver screening"]
            },
            # ONCOLOGY
            {
                "id": "r044", "intent": "oncology", "active": True,
                "keywords": ["cancer", "oncology", "oncologist", "tumor", "chemotherapy", "radiation", "chemo", "biopsy", "malignant", "benign"],
                "patterns": [r"(cancer|oncology|tumor|chemotherapy|radiation|chemo|oncologist)"],
                "response": "🎗️ **Oncology & Cancer Care:**\n\n**Our Cancer Care Services:**\n• Medical oncology (chemotherapy)\n• Radiation oncology\n• Surgical oncology\n• Cancer screening & early detection\n• Palliative care & pain management\n• Survivorship programs\n• Genetic counseling\n\n**Cancer Screenings Available:**\n• Breast (mammogram)\n• Cervical (Pap smear)\n• Colon (colonoscopy)\n• Lung (low-dose CT)\n• Skin (dermatology exam)\n• Prostate (PSA test)\n\n**Support Services:**\n• Cancer support groups\n• Oncology social workers\n• Nutritional support\n\n💙 *You are not alone. Our compassionate team is here.*\n\n📞 Cancer care: **1-800-CANCER-CARE**",
                "quick_replies": ["Cancer screening", "Oncology consultation", "Support resources", "Second opinion"]
            },
            # ACCESSIBILITY
            {
                "id": "r045", "intent": "accessibility", "active": True,
                "keywords": ["wheelchair", "disabled", "disability", "accessibility", "handicap", "hearing impaired", "visually impaired", "sign language", "interpreter"],
                "patterns": [r"(wheelchair|disabled|disability|accessibility|hearing impaired|sign language|interpreter)"],
                "response": "♿ **Accessibility & Accommodation Services:**\n\n**Physical Accessibility:**\n• Wheelchair ramps at all entrances\n• Elevators throughout the building\n• Accessible restrooms on every floor\n• Wheelchair & mobility aid loan program\n• Accessible parking (20 spaces near entrance)\n\n**Communication Accessibility:**\n• Sign language interpreters (24-hour notice)\n• Language interpreters (40+ languages)\n• Large print materials available\n• Audio assistance devices\n• Braille signage throughout\n\n**Requesting Accommodations:**\nPlease inform us when booking:\n📞 **1-800-ACCESS-1**\n📧 accessibility@medicare-clinic.com\n\n*We are committed to serving ALL patients with dignity.*",
                "quick_replies": ["Request interpreter", "Wheelchair assistance", "Special accommodations", "Language services"]
            },
            # PHARMACY
            {
                "id": "r046", "intent": "pharmacy", "active": True,
                "keywords": ["pharmacy", "pharmacist", "drug store", "pick up medication", "medication available", "drug interaction", "side effects"],
                "patterns": [r"(pharmacy|pharmacist|pick up.*(medication|prescription)|drug interaction)"],
                "response": "💊 **In-Clinic Pharmacy Services:**\n\n**Location:** Ground Floor, Building A (near main entrance)\n\n**Hours:**\n• Mon–Fri: 8:00 AM – 8:00 PM\n• Saturday: 9:00 AM – 5:00 PM\n• Sunday: 10:00 AM – 3:00 PM\n\n**Services:**\n• Prescription filling (most ready in 20 min)\n• OTC medication consultations\n• Medication synchronization\n• Blister packaging for complex regimens\n• Medication review consultations\n• Drug interaction checks\n• Immunizations\n\n**Delivery:**\nFree home delivery for prescriptions within 10 miles!\n\n📞 Pharmacy direct: **(555) 789-0123**",
                "quick_replies": ["Refill prescription", "Delivery options", "Drug interaction check", "OTC advice"]
            },
            # SOCIAL WORK
            {
                "id": "r047", "intent": "social_work", "active": True,
                "keywords": ["social worker", "financial help", "assistance", "hardship", "affordable", "low income", "free care", "charity", "support services"],
                "patterns": [r"(social worker|financial.*(help|assistance|hardship)|low income|free care|charity)"],
                "response": "💙 **Patient Support & Social Services:**\n\nWe believe healthcare should be accessible to everyone!\n\n**Financial Assistance:**\n• Sliding scale fees based on income\n• Free care for qualifying patients\n• Payment plans (0% interest)\n• Pharmaceutical assistance programs\n• Medicaid enrollment assistance\n\n**Social Work Services:**\n• Housing & transportation coordination\n• Food security referrals\n• Mental health crisis support\n• Domestic violence resources\n• Disability benefit applications\n• Caregiver support\n\n**How to Apply:**\nSpeak to any staff member, or visit Room 101 (Social Work Office)\nMon–Fri 9am–5pm\n\n📞 **1-800-SOC-WORK**",
                "quick_replies": ["Financial assistance", "Social worker appointment", "Community resources", "Insurance help"]
            },
            # HOME HEALTH
            {
                "id": "r048", "intent": "home_health", "active": True,
                "keywords": ["home health", "home care", "nurse at home", "in-home care", "home visit", "elderly care", "caregiver"],
                "patterns": [r"(home health|home care|nurse at home|in.home care|home visit)"],
                "response": "🏠 **Home Health Care Services:**\n\n**Available In-Home Services:**\n• Skilled nursing visits\n• Wound care & dressing changes\n• IV therapy administration\n• Physical & occupational therapy\n• Speech therapy\n• Medication management\n• Vital signs monitoring\n• Post-surgical care\n\n**Who Qualifies:**\n• Homebound patients\n• Post-hospital discharge\n• Chronic disease management\n• Elderly & frail adults\n\n**Cost:**\nMost home health covered by Medicare, Medicaid, and major insurance plans.\n\n**Referral:** Your doctor must authorize home health services.\n\n📞 Home Health: **1-800-HOME-HLTH**",
                "quick_replies": ["Home health referral", "Post-surgery home care", "Elderly care services", "Insurance coverage"]
            },
            # SECOND OPINION
            {
                "id": "r049", "intent": "second_opinion", "active": True,
                "keywords": ["second opinion", "another doctor", "different opinion", "not sure about diagnosis", "unsure"],
                "patterns": [r"second opinion|another doctor|different diagnosis"],
                "response": "🔍 **Seeking a Second Opinion:**\n\nWe completely support patients seeking second opinions — it's your right!\n\n**How to Request:**\n1. Call our **Second Opinion Coordinator** at **1-800-2ND-OPNION**\n2. Provide your current diagnosis and medical records\n3. We'll match you with an appropriate specialist\n4. Appointment within 5–7 business days\n\n**We Accept Referrals From:**\n• Other hospitals and clinics\n• Out-of-state providers\n• International patients\n\n**What to Bring:**\n• All previous test results\n• Imaging (X-rays, MRI, CT scans)\n• List of current medications\n• Previous treatment history\n\n💙 *An informed patient is an empowered patient.*",
                "quick_replies": ["Request second opinion", "Transfer my records", "Specialist consultation", "Contact coordinator"]
            },
            # THANK YOU / GOODBYE
            {
                "id": "r050", "intent": "goodbye", "active": True,
                "keywords": ["thank you", "thanks", "bye", "goodbye", "see you", "that's all", "done", "exit", "quit"],
                "patterns": [r"^(bye|goodbye|thanks|thank you|that.?s all)"],
                "response": "😊 You're very welcome! Thank you for choosing **MediCare Assistant**.\n\n**Quick Reminders:**\n• 📱 Download our app for instant access\n• 🖥️ Manage everything at **myhealth.medicare-clinic.com**\n• 📞 24/7 nurse line: **1-800-NURS-HELP**\n• 🚨 Emergencies: Always call **911** first\n\nWe're here whenever you need us. Take care and stay healthy! 💙",
                "quick_replies": ["Start over", "Book appointment", "Contact us"]
            },
            # WHO ARE YOU
            {
                "id": "r051", "intent": "about_bot", "active": True,
                "keywords": ["who are you", "what are you", "are you a bot", "are you human", "are you ai", "chatbot", "robot"],
                "patterns": [r"(who|what).*(are you|is this)", r"(bot|ai|robot|human|chatbot)"],
                "response": "🤖 I'm **MediCare AI Assistant**, a smart healthcare chatbot designed to help you navigate our healthcare services quickly and easily!\n\n**I can help you with:**\n• Booking and managing appointments\n• Finding the right doctor or specialist\n• Answering questions about our services\n• Providing health information and guidance\n• Connecting you with emergency services when needed\n\n**I'm available 24/7** — even when the clinic is closed!\n\n⚠️ *I'm a rule-based assistant and cannot provide medical diagnoses. Always consult a licensed physician for medical advice.*\n\nIs there anything I can help you with today?",
                "quick_replies": ["Book appointment", "Find a doctor", "Clinic information", "Emergency help"]
            },
            # CONTACT
            {
                "id": "r052", "intent": "contact", "active": True,
                "keywords": ["contact", "phone number", "call", "email", "reach", "get in touch", "speak to someone", "human", "real person"],
                "patterns": [r"(contact|call|email|speak to|talk to).*(clinic|doctor|someone|human|staff|reception)"],
                "response": "📞 **Contact MediCare Clinic:**\n\n**Main Reception:** 1-800-MEDICARE\n**Emergency:** 911 (always) or 1-800-MED-EMER\n**Nurse Advice Line:** 1-800-NURS-HELP (24/7)\n**Billing:** 1-800-BILL-MED\n**Pharmacy:** (555) 789-0123\n**Portal Support:** 1-800-PORTAL-1\n\n**Email:**\n📧 info@medicare-clinic.com\n📧 billing@medicare-clinic.com\n📧 portal-support@medicare-clinic.com\n\n**Live Chat:** Available on our website\n**Fax:** (555) 234-5678\n\n**In Person:**\n123 Healthcare Blvd — Mon–Sat, 7am–8pm\n\nWould you like to speak to someone right now?",
                "quick_replies": ["Call reception", "Send a message", "Live chat", "Visit us"]
            },
            # PEDIATRIC VACCINES
            {
                "id": "r053", "intent": "child_vaccines", "active": True,
                "keywords": ["child vaccine", "kids vaccine", "baby vaccine", "childhood immunization", "mmr", "dtap", "childhood vaccine schedule"],
                "patterns": [r"(child|baby|infant|kid).*(vaccine|vaccination|immunization|shot)"],
                "response": "💉 **Childhood Vaccination Schedule:**\n\n**Birth – 6 weeks:** Hepatitis B\n**2 months:** DTaP, IPV, Hib, PCV15, Rotavirus\n**4 months:** DTaP, IPV, Hib, PCV15, Rotavirus\n**6 months:** DTaP, IPV, Hib, PCV15, Influenza (annual)\n**12–15 months:** MMR, Varicella, Hep A, PCV15\n**4–6 years:** DTaP booster, MMR booster, Varicella booster\n**11–12 years:** HPV, Tdap, Meningococcal\n\n**Walk-in Available:** Mon–Sat 9am–4pm\n**Cost:** Covered by most insurance & state programs (VFC for qualifying families)\n\n📋 Bring your child's vaccination record to every visit!",
                "quick_replies": ["Schedule child vaccines", "What vaccines are needed?", "VFC program", "Pediatric appointment"]
            },
            # HOSPICE / PALLIATIVE
            {
                "id": "r054", "intent": "palliative_care", "active": True,
                "keywords": ["hospice", "palliative", "end of life", "terminal", "comfort care", "dying", "death", "elderly", "serious illness"],
                "patterns": [r"(hospice|palliative care|end of life|terminal.*(illness|care))"],
                "response": "🕊️ **Palliative & Hospice Care:**\n\nOur compassionate team provides specialized care focused on comfort, dignity, and quality of life.\n\n**Palliative Care** (alongside curative treatment):\n• Pain and symptom management\n• Emotional and spiritual support\n• Care coordination\n• Family counseling\n• Can begin at any stage of illness\n\n**Hospice Care** (for end-of-life):\n• In-home hospice services\n• Inpatient hospice facility\n• Bereavement support for families\n• Chaplain & spiritual care\n• 24/7 on-call nursing\n\n💙 *Our team is honored to walk alongside patients and families during these sacred moments.*\n\n📞 Palliative Care: **1-800-PALLIAT**",
                "quick_replies": ["Palliative care referral", "Hospice eligibility", "Family counseling", "Pain management"]
            },
            # WOMEN'S HEALTH
            {
                "id": "r055", "intent": "womens_health", "active": True,
                "keywords": ["women", "woman", "female", "pap smear", "mammogram", "pcos", "menstrual", "period", "pelvic", "contraception", "birth control"],
                "patterns": [r"(pap smear|mammogram|pcos|menstrual|birth control|contraception|women.?s health|female health)"],
                "response": "🌸 **Women's Health Services:**\n\n**Preventive Screenings:**\n• Pap smear & HPV test (every 3–5 years, 21+)\n• Mammogram (annually, 40+)\n• Pelvic exams\n• STI screening\n• Bone density (DEXA)\n\n**Reproductive Health:**\n• Contraception counseling (pill, IUD, implant, patch)\n• PCOS management\n• Fertility assessments\n• Menopause management\n• Hormone replacement therapy\n\n**Menstrual Health:**\n• Heavy period treatment\n• Endometriosis care\n• PMDD management\n\n**OB-GYN Team:**\n👩‍⚕️ Dr. Emma Rodriguez & Dr. Sarah Kim\n\nAnnual well-woman visit recommended for all women 21+!",
                "quick_replies": ["Book pap smear", "Mammogram appointment", "Birth control consult", "OB-GYN visit"]
            }
        ]
        self._save_rules_to_file(rules)
        return rules

    def _save_rules_to_file(self, rules):
        with open(RULES_FILE, 'w') as f:
            json.dump(rules, f, indent=2)
