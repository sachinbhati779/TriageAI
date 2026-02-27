# Triage AI — Enterprise Customer Triage Engine

> AI-powered operational governance engine that automates customer input classification, severity assignment, and enterprise policy enforcement for large retail enterprises.

**"Unlike generic ticketing AI, this system enforces enterprise policy intelligence and SLA governance through adaptive rule reasoning."**

---

## 🏗️ Architecture

```
Customer Text → AI Classification → Sentiment Analysis → Policy Engine → Severity + Routing → SLA Monitoring
```

| Component | Tech |
|-----------|------|
| Frontend | Next.js 14, TypeScript, TailwindCSS, Framer Motion, Recharts |
| Backend | FastAPI, Python 3.11, SQLAlchemy, SQLite |
| AI Engine | Keyword NLP classification, Sentiment analysis, Rule engine |
| Auth | JWT + bcrypt, Role-based access (Admin/Agent/Manager) |

---

## 🚀 Quick Start

### Prerequisites
- **Node.js** 18+ and **npm**
- **Python** 3.10+

### 1. Start Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The backend will:
- Create the SQLite database automatically
- Seed 40+ sample tickets, 12 policy rules, and 3 demo users
- API docs available at http://localhost:8000/docs

### 2. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000

### 3. Docker (Alternative)

```bash
docker-compose up --build
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/analyze-ticket` | Analyze customer text |
| GET | `/api/tickets` | List tickets (filter by severity/category) |
| GET | `/api/dashboard-metrics` | Dashboard KPIs |
| GET | `/api/dashboard/trend` | 7-day ticket trend |
| GET | `/api/dashboard/recent-tickets` | Live ticket feed |
| POST | `/api/upload-policy` | Upload PDF/text policy |
| GET | `/api/policies` | List active rules |
| POST | `/api/policies` | Create manual rule |
| DELETE | `/api/policies/{id}` | Deactivate rule |
| POST | `/api/demo/simulate` | Generate demo ticket |
| POST | `/api/auth/login` | Login |
| POST | `/api/auth/register` | Register |

### Example: Analyze Ticket

```bash
curl -X POST http://localhost:8000/api/analyze-ticket \
  -H "Content-Type: application/json" \
  -d '{"text": "My refund has been pending for 15 days. Unacceptable!"}'
```

Response:
```json
{
  "category": "Problem",
  "severity": "Sev-1",
  "sentiment_score": -0.65,
  "routed_to": "Escalation - Finance Department",
  "policy_triggered": "Sev-1 — Escalate to Finance for immediate processing",
  "confidence": 0.82
}
```

---

## 🎥 Demo Mode

Toggle **"Demo Simulation"** on the Dashboard page to auto-generate sample tickets every 3 seconds with live dashboard updates.

### Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@triageai.com | admin123 |
| Agent | agent@triageai.com | agent123 |
| Manager | manager@triageai.com | manager123 |

---

## 📊 SLA Thresholds

| Severity | Resolution Time |
|----------|----------------|
| Sev-1 | 4 hours |
| Sev-2 | 24 hours |
| Sev-3 | 72 hours |

---

## ☁️ Deployment

### Frontend → Vercel
```bash
cd frontend
npx vercel --prod
```
Set `NEXT_PUBLIC_API_URL` to your backend URL.

### Backend → Render / Railway
1. Push backend to GitHub
2. Connect to Render/Railway
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `uvicorn app.main:app --host 0.0.0.0 --port 8000`
5. Set environment variables: `SECRET_KEY`, `DATABASE_URL`

---

## 📁 Project Structure

```
triage AI/
├── frontend/               # Next.js App
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx          # Landing
│   │   │   ├── dashboard/       # KPI Dashboard
│   │   │   ├── analyze/         # Ticket Analysis
│   │   │   └── policies/        # Policy Management
│   │   ├── components/          # Sidebar, Particles
│   │   └── lib/api.ts           # API Client
│   └── Dockerfile
├── backend/                # FastAPI
│   ├── app/
│   │   ├── main.py             # App entry
│   │   ├── ai_engine.py        # AI Classification
│   │   ├── rule_engine.py      # Policy Engine
│   │   ├── models.py           # DB Models
│   │   ├── auth.py             # JWT Auth
│   │   ├── seed.py             # Demo Data
│   │   └── routers/            # API Endpoints
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```
