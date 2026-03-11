# 🏥 MediCare AI Assistant
### A Professional Rule-Based Healthcare Chatbot System

> A full-stack healthcare appointment assistant demonstrating real-world rule-based NLP systems, built with **React + Vite** (frontend) and **Python Flask** (backend).

---

## 📸 Features Overview

| Feature | Details |
|--------|---------|
| 💬 Chat Interface | Modern AI-style chat with message bubbles & timestamps |
| 🤖 Rule Engine | **55 intelligent healthcare rules** with keyword + pattern matching |
| ⚡ Quick Replies | Context-aware suggestion buttons |
| ⭐ Feedback System | Star rating on every bot message |
| 📊 Analytics Dashboard | Intent tracking, message counts, rating charts |
| ⚙️ Admin Rules Panel | Add/delete rules without coding |
| 📋 Conversation Logs | Full history with CSV export |
| 💻 Typing Indicator | Realistic animated typing simulation |
| 📱 Responsive Design | Mobile-friendly dark UI |
| 🔄 Session Restart | One-click conversation reset |

---

## 🏗️ Architecture

```
medicare-chatbot/
├── backend/
│   ├── app.py              ← Flask REST API (6 endpoints)
│   ├── rules_engine.py     ← NLP Rule Engine (55+ rules)
│   ├── analytics.py        ← Analytics tracking module
│   ├── logger.py           ← Conversation logging module
│   ├── rules.json          ← Auto-generated rules database
│   ├── analytics_data.json ← Persistent analytics store
│   ├── chat_logs.json      ← Conversation log store
│   └── requirements.txt    ← Python dependencies
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx         ← Main React application
│   │   └── main.jsx        ← Entry point
│   ├── index.html          ← HTML shell
│   ├── package.json        ← Node dependencies
│   └── vite.config.js      ← Vite configuration
│
├── start.sh                ← One-command startup script
└── README.md               ← This file
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 18+
- npm

### Option 1: One-Command Start
```bash
chmod +x start.sh
./start.sh
```

### Option 2: Manual Start

**Backend:**
```bash
cd backend
pip install flask flask-cors
python app.py
# Running at http://localhost:5000
```

**Frontend (new terminal):**
```bash
cd frontend
npm install
npm run dev
# Running at http://localhost:3000
```

Then open **http://localhost:3000** in your browser!

---

## 🧠 Rule Engine Architecture

### How It Works

The rule-based NLP engine uses a **weighted keyword scoring + regex pattern matching** system:

```python
# Scoring algorithm
for each rule:
    score = keyword_matches(message, rule.keywords)  # exact + fuzzy
    if regex_pattern_matches:
        score += 2  # bonus for pattern match
    if context_required and context_mismatch:
        score *= 0.3  # penalty for wrong context
```

### Intent Resolution
- If `best_score >= 0.5` → Return matching rule response
- If `best_score < 0.5` → Return fallback with suggestions

### Fuzzy Matching
Uses `SequenceMatcher` with 82% similarity threshold to handle typos:
- "appoinment" → matches "appointment"
- "cansell" → matches "cancel"

---

## 📋 The 55 Healthcare Rules

| # | Intent | Example Triggers |
|---|--------|-----------------|
| 1 | greeting | hello, hi, hey, good morning |
| 2 | book_appointment | book, schedule, make an appointment |
| 3 | cancel_appointment | cancel, reschedule, postpone |
| 4 | emergency | chest pain, can't breathe, 911, unconscious |
| 5 | find_doctor | find doctor, which specialist, recommend |
| 6 | hours | open hours, when, timing, schedule |
| 7 | location | address, directions, where is, map |
| 8 | insurance | coverage, insurance plan, in-network |
| 9 | prescription | refill, medication, pharmacy, rx |
| 10 | telehealth | virtual, video call, online consultation |
| 11 | covid_testing | covid, pcr, rapid test, vaccine |
| 12 | mental_health | anxiety, depression, therapy, counseling |
| 13 | symptoms_general | pain, sick, headache, dizzy, nausea |
| 14 | lab_results | test results, blood work, reports |
| 15 | billing | cost, pay, invoice, statement, fees |
| 16 | pediatrics | child, baby, kids, pediatrician |
| 17 | vaccination | vaccine, flu shot, immunization, booster |
| 18 | radiology | x-ray, MRI, CT scan, ultrasound |
| 19 | surgery | operation, procedure, pre-op, post-op |
| 20 | maternity | pregnant, prenatal, OB-GYN, delivery |
| 21 | physical_therapy | physio, rehab, sports injury |
| 22 | dental | dentist, teeth, cavity, filling |
| 23 | dermatology | skin, rash, acne, eczema, mole |
| 24 | cardiology | heart, ECG, cholesterol, hypertension |
| 25 | neurology | brain, migraine, seizure, stroke |
| 26 | patient_portal | online account, login, patient portal |
| 27 | referral | referral, see specialist, get referred |
| 28 | blood_pressure | BP check, hypertension, blood pressure |
| 29 | diabetes | blood sugar, insulin, A1C, diabetic |
| 30 | orthopedics | bone, joint, fracture, arthritis, spine |
| 31 | wait_times | how long, queue, waiting, busy |
| 32 | parking | car park, disabled parking, free parking |
| 33 | medical_records | records request, health history, transfer |
| 34 | nutrition | diet, dietitian, weight loss, meal plan |
| 35 | ophthalmology | eye, vision, cataract, glaucoma, LASIK |
| 36 | ent | ear, nose, throat, hearing, sinusitis |
| 37 | urology | kidney, bladder, prostate, UTI |
| 38 | endocrinology | thyroid, hormone, PCOS, menopause |
| 39 | rheumatology | lupus, arthritis, fibromyalgia, gout |
| 40 | allergy | allergic, asthma, hay fever, hives |
| 41 | occupational_health | work injury, pre-employment, drug test |
| 42 | sleep | insomnia, sleep apnea, CPAP, snoring |
| 43 | gastroenterology | colonoscopy, acid reflux, IBS, liver |
| 44 | oncology | cancer, tumor, chemotherapy, radiation |
| 45 | accessibility | wheelchair, disability, sign language |
| 46 | pharmacy | pharmacist, prescription pickup, drug store |
| 47 | social_work | financial help, low income, assistance |
| 48 | home_health | home care, in-home nurse, home visit |
| 49 | second_opinion | different doctor, unsure about diagnosis |
| 50 | goodbye | thank you, bye, done, exit, that's all |
| 51 | about_bot | who are you, are you AI, chatbot |
| 52 | contact | phone number, email, speak to someone |
| 53 | child_vaccines | childhood immunization, baby shots, MMR |
| 54 | palliative_care | hospice, end of life, comfort care |
| 55 | womens_health | pap smear, mammogram, PCOS, menstrual |

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chat` | Send message, get response |
| POST | `/api/feedback` | Submit star rating |
| GET | `/api/analytics` | Get analytics summary |
| GET | `/api/rules` | List all rules |
| POST | `/api/rules` | Add new rule |
| PUT | `/api/rules/:id` | Update existing rule |
| DELETE | `/api/rules/:id` | Delete a rule |
| GET | `/api/logs` | Get conversation logs |
| GET | `/api/health` | Health check |

### Chat API Example
```json
// POST /api/chat
{
  "message": "I need to book an appointment",
  "session_id": "session_12345",
  "context": {}
}

// Response
{
  "message": "📅 I'd be happy to help you book an appointment!...",
  "intent": "book_appointment",
  "quick_replies": ["General consultation", "Find a specialist"],
  "context": {"current_intent": "book_appointment"},
  "timestamp": "2026-03-11T10:30:00"
}
```

---

## 🎨 UI Components

- **Chat Window** — Scrollable message history with smooth animations
- **Message Bubbles** — Color-coded (green for bot, purple for user)
- **Typing Indicator** — Animated 3-dot bouncing effect
- **Quick Reply Buttons** — Context-sensitive suggestion chips
- **Star Rating** — Appears on hover over bot messages
- **Admin Sidebar** — Analytics, Rules Manager, Conversation Logs
- **Top Navigation** — Quick access to Appointments, Doctors, Emergency

---

## 🧩 Adding New Rules (Admin Panel)

1. Click the **⚙️ Settings** icon in the sidebar
2. Click **"Add Rule"**
3. Fill in:
   - **Intent Name**: e.g., `blood_donation`
   - **Keywords**: `donate blood, blood bank, give blood`
   - **Response**: Your chatbot response
   - **Quick Replies**: `Find donation center, Eligibility requirements`
4. Click **Save Rule**

No code changes needed — the rule is live immediately!

---

## 📊 Analytics Features

The analytics dashboard tracks:
- **Total messages** processed
- **Top 10 most queried intents** (with bar charts)
- **Average feedback rating** across all sessions
- **Rating distribution** (1–5 star breakdown)
- **Daily message counts**

---

## 🏫 Academic Project Notes

### Real-World Application
This chatbot demonstrates how healthcare providers like **Mayo Clinic**, **Kaiser Permanente**, and **NHS** use rule-based systems to:
- Reduce call center volume by 40–60%
- Provide instant 24/7 patient guidance
- Triage patients to appropriate care levels
- Collect health data before appointments

### Rule-Based vs ML Chatbots
| Factor | Rule-Based (This Project) | ML/NLP (e.g., ChatGPT) |
|--------|--------------------------|------------------------|
| Accuracy | High for defined scope | Variable |
| Transparency | Fully explainable | Black box |
| Healthcare compliance | Easier to audit | Complex |
| Setup cost | Low | High |
| Customization | Easy | Requires retraining |
| Hallucination risk | None | Present |

### Key Learnings
1. **Intent detection** using keyword + pattern matching
2. **Context management** across conversation turns
3. **REST API design** for chatbot systems
4. **Analytics and logging** for production chatbots
5. **Admin tooling** for non-technical rule management

---

## 👨‍💻 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Vite 5, CSS-in-JS |
| Backend | Python 3, Flask 3, Flask-CORS |
| NLP Engine | Custom rule-based engine (difflib) |
| Data Storage | JSON files (scalable to PostgreSQL) |
| Fonts | Plus Jakarta Sans (Google Fonts) |
| Deployment | Any cloud (Vercel + Railway recommended) |

---

## 🚀 Deployment

### Frontend (Vercel)
```bash
cd frontend
npm run build
# Deploy /dist folder to Vercel
```

### Backend (Railway / Render)
```bash
# Add gunicorn to requirements.txt
pip install gunicorn
gunicorn app:app
```

---

*Built for academic demonstration of rule-based AI systems in healthcare. Not for actual medical use.*
