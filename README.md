# 🎯 TalentMatch Pro — AI-Powered Internal Hiring Tool

An MVP internal resource management tool that helps Project Managers create resource requests,
auto-generate Job Descriptions, and match candidates from an internal talent pool.

---

## 📁 Project Structure

```
talentmatch-pro/
│
├── index.html                    ← Main Dashboard (entry point)
│
├── frontend/
│   ├── css/
│   │   └── style.css             ← Global dark-mode stylesheet
│   ├── js/
│   │   ├── utils.js              ← Shared API helpers, toasts, utilities
│   │   └── layout.js             ← Shared layout helpers
│   └── pages/
│       ├── create-request.html   ← PM: Create resource request + generate JD
│       ├── requests.html         ← PM: View all requests
│       ├── add-candidate.html    ← RMG: Add candidate profile
│       ├── candidates.html       ← RMG: View all candidates
│       ├── match.html            ← PM Dashboard: Match candidates to requests
│       └── selections.html       ← History of fulfilled selections
│
├── backend/
│   ├── app.py                    ← Flask REST API (all routes)
│   └── requirements.txt          ← Python dependencies
│
└── database/
    ├── schema.sql                ← SQLite schema reference
    └── talentmatch.db            ← Auto-created by app.py on first run
```

---

## 🚀 How to Run the Project

### Step 1 — Prerequisites

Make sure you have installed:
- **Python 3.8+**  → `python --version`
- **pip**          → `pip --version`

### Step 2 — Install Backend Dependencies

```bash
cd talentmatch-pro/backend
pip install -r requirements.txt
```

This installs:
- `flask` — Web framework
- `flask-cors` — Cross-Origin support (lets frontend talk to backend)

### Step 3 — Start the Backend Server

```bash
# From the backend/ folder:
python app.py
```

You should see:
```
✅ Database initialized successfully.
🚀 TalentMatch Pro Backend running at http://localhost:5000
```

The SQLite database is **auto-created** at `database/talentmatch.db` on first run.

### Step 4 — Open the Frontend

Open `index.html` in your browser. The simplest way:

**Option A — Direct file open:**
```
Just double-click talentmatch-pro/index.html
```

**Option B — Use a simple HTTP server (recommended):**
```bash
# From the talentmatch-pro/ root folder:
python -m http.server 8080
# Then open: http://localhost:8080
```

### Step 5 — Load Sample Data

On the Dashboard, click the **"🌱 Seed Sample Data"** card to auto-insert 8 sample candidates.

---

## 📋 Step-by-Step Usage Guide

### As a Project Manager (PM):

1. **Create Request** → Go to "New Request" in the sidebar
   - Fill in Project Name, Role, Duration, Start Date, Resources, Keywords
   - Click **"Create Request & Generate JD"**
   - A structured Job Description is auto-generated from your keywords

2. **Find Matches** → Go to "Find Matches"
   - Select your pending request from the dropdown
   - Click **"Find Matches"**
   - View candidates sorted by match % with visual score bars
   - Click **"✅ Select"** on the best candidate

3. **View Selections** → Go to "Selections" to see fulfilled requests

### As an RMG Team Member:

1. **Add Candidates** → Go to "Add Candidate"
   - Enter name, years of experience, and comma-separated skills
   - Click **"Add Candidate"**

2. **View Pool** → Go to "Candidates" to see all profiles and their availability status

---

## 🔌 REST API Endpoints

| Method | Endpoint                  | Description                          |
|--------|---------------------------|--------------------------------------|
| GET    | `/api/dashboard`          | Stats: total/fulfilled/pending       |
| GET    | `/api/requests`           | All resource requests                |
| POST   | `/api/requests`           | Create a new request + generate JD   |
| GET    | `/api/requests/<id>`      | Single request details               |
| POST   | `/api/generate-jd`        | Preview JD without saving            |
| GET    | `/api/candidates`         | All candidates                       |
| POST   | `/api/candidates`         | Add a new candidate                  |
| DELETE | `/api/candidates/<id>`    | Delete a candidate                   |
| GET    | `/api/match/<request_id>` | Match candidates to a request        |
| POST   | `/api/select`             | Select a candidate for a request     |
| GET    | `/api/selections`         | All selection history                |
| POST   | `/api/seed`               | Insert sample candidate data         |

---

## 🧠 How the Matching Works

The matching algorithm is simple and transparent:

```
Match % = (Keywords found in candidate skills) ÷ (Total JD keywords) × 100
```

- **Partial matches count** — "Python" matches "Python Flask" and vice versa
- Results are **sorted highest to lowest** match %
- Visual color coding:
  - 🟢 Green = 70%+ (Strong match)
  - 🟡 Yellow = 40–69% (Moderate match)
  - 🔴 Red = 0–39% (Weak match)

---

## 🧪 Sample Test Data

**Sample Request:**
- Project: "Apollo E-Commerce Platform"
- Role: "Full Stack Developer"
- Keywords: `Python, React, PostgreSQL, Docker, REST API`

**Expected matches (with seeded candidates):**
| Candidate     | Skills overlap            | Expected % |
|---------------|---------------------------|------------|
| Alice Johnson | Python, PostgreSQL, Docker, REST API | ~80% |
| Grace Kim     | Python, REST API           | ~40%   |
| Bob Smith     | React                      | ~20%   |

---

## 🛠️ Tech Stack

| Layer     | Technology              |
|-----------|-------------------------|
| Frontend  | HTML5, CSS3, Vanilla JS |
| Backend   | Python 3 + Flask        |
| Database  | SQLite (file-based)     |
| API Style | REST JSON               |
| Fonts     | Plus Jakarta Sans, JetBrains Mono |

---

## 🔮 Future Enhancements (Beyond MVP)

- [ ] Login / Role-based access (PM vs RMG)
- [ ] Resume PDF upload for candidates
- [ ] Email notifications on selection
- [ ] Export to Excel / CSV
- [ ] More advanced NLP matching (spaCy / TF-IDF)
- [ ] Charts & analytics dashboard
- [ ] Multi-request fulfillment

---

*Built with ❤️ as an internal hiring MVP.*
