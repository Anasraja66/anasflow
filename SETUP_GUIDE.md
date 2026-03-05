# 🚀 ANASFLOW MVP - COMPLETE SETUP GUIDE

## Anas Bhai Ke Liye - Step-by-Step Instructions

---

## 📦 PROJECT STRUCTURE

```
anasflow-mvp/
├── backend/                    # Python FastAPI backend
│   ├── app/
│   │   ├── main.py            # Main API routes
│   │   ├── models.py          # Database models
│   │   ├── database.py        # DB connection
│   │   ├── auth.py            # JWT authentication
│   │   └── ghl_service.py     # GoHighLevel API integration
│   ├── requirements.txt       # Python dependencies
│   └── .env.example          # Environment variables template
│
├── frontend/                  # React frontend
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/           # Page components
│   │   └── services/        # API services
│   ├── package.json         # Node dependencies
│   └── vite.config.js       # Vite configuration
│
└── docs/                     # Documentation
    └── SETUP.md             # This file!
```

---

## 🛠️ PART 1: BACKEND SETUP (Python + FastAPI)

### Step 1: Install Python (if not installed)

```bash
# Check if Python installed
python3 --version  # Should be 3.9+

# If not installed:
# Mac: brew install python@3.11
# Ubuntu: sudo apt install python3.11
# Windows: Download from python.org
```

### Step 2: Create Virtual Environment

```bash
cd anasflow-mvp/backend

# Create virtual environment
python3 -m venv venv

# Activate it
# Mac/Linux:
source venv/bin/activate

# Windows:
venv\Scripts\activate

# You should see (venv) in your terminal now
```

### Step 3: Install Dependencies

```bash
# Install all Python packages
pip install -r requirements.txt

# This will install:
# - FastAPI (web framework)
# - PostgreSQL driver
# - JWT auth
# - HTTP client (for GHL API)
# - etc.
```

### Step 4: Setup PostgreSQL Database

**Option A: Install Locally**

```bash
# Mac:
brew install postgresql@15
brew services start postgresql@15

# Ubuntu:
sudo apt install postgresql postgresql-contrib
sudo service postgresql start

# Windows: Download from postgresql.org

# Create database
psql postgres
CREATE DATABASE anasflow;
CREATE USER anasflow_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE anasflow TO anasflow_user;
\q
```

**Option B: Use Railway.app (Easier!)**

1. Go to railway.app
2. Sign up (free tier available)
3. Create new project → PostgreSQL
4. Copy connection string (looks like: postgresql://user:pass@host:port/db)

### Step 5: Configure Environment Variables

```bash
# Copy example env file
cp .env.example .env

# Edit .env file
nano .env  # or use any text editor

# Fill in these values:
DATABASE_URL=postgresql://user:password@localhost:5432/anasflow
SECRET_KEY=generate-random-secret-here  # Run: openssl rand -hex 32
GHL_API_BASE_URL=https://rest.gohighlevel.com/v2
```

### Step 6: Run Database Migrations

```bash
# Create tables
python -m app.models

# Or use Alembic (for production):
alembic upgrade head
```

### Step 7: Start Backend Server

```bash
# Run development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# You should see:
# INFO:     Uvicorn running on http://0.0.0.0:8000
# INFO:     Application startup complete.

# Test it:
# Open browser: http://localhost:8000
# You should see: {"app": "AnasFlow API", "status": "running"}
```

---

## ⚛️ PART 2: FRONTEND SETUP (React + Vite)

### Step 1: Install Node.js (if not installed)

```bash
# Check if Node installed
node --version  # Should be 18+
npm --version

# If not installed:
# Mac: brew install node
# Ubuntu: sudo apt install nodejs npm
# Windows: Download from nodejs.org
```

### Step 2: Install Dependencies

```bash
cd anasflow-mvp/frontend

# Install all packages
npm install

# This will install:
# - React
# - React Router
# - Tailwind CSS
# - Axios (API client)
# - Recharts (graphs)
# - etc.
```

### Step 3: Configure API URL

```bash
# Create .env file
echo "VITE_API_URL=http://localhost:8000" > .env
```

### Step 4: Start Frontend Server

```bash
# Run development server
npm run dev

# You should see:
# VITE v5.0.8  ready in 500 ms
# ➜  Local:   http://localhost:5173/
# ➜  Network: use --host to expose

# Open browser: http://localhost:5173
```

---

## 🧪 PART 3: TESTING THE MVP

### Test 1: Register User

```bash
# Using curl:
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "anas@example.com",
    "password": "testpass123",
    "full_name": "Anas",
    "company_name": "AnasFlow"
  }'

# Or use frontend: http://localhost:5173/register
```

### Test 2: Login

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=anas@example.com&password=testpass123"

# You'll get back:
# {
#   "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
#   "token_type": "bearer"
# }

# Save this token!
```

### Test 3: Connect GoHighLevel

You need a GoHighLevel API key. Get it from:
1. Login to GoHighLevel
2. Go to Settings → Integrations → API
3. Create new API key
4. Copy it

```bash
# Connect GHL (replace TOKEN with your JWT from login)
curl -X POST http://localhost:8000/platforms/connect \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "platform_type": "gohighlevel",
    "api_key": "YOUR_GHL_API_KEY",
    "platform_name": "My GHL Account"
  }'
```

### Test 4: Sync Data

```bash
# Sync GHL data (replace {platform_id} with ID from previous response)
curl -X POST http://localhost:8000/platforms/1/sync \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# This will:
# ✅ Fetch all sub-accounts (clients)
# ✅ Discover agents in each sub-account
# ✅ Save to database
```

### Test 5: View Dashboard

```bash
# Get dashboard stats
curl http://localhost:8000/dashboard/stats \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# You'll see:
# {
#   "total_agents": 47,
#   "active_agents": 45,
#   "failed_agents": 2,
#   "total_clients": 12,
#   "conversations_today": 234
# }
```

---

## 🚀 PART 4: DEPLOYMENT (Production)

### Option A: Railway.app (Easiest!)

**Backend:**
1. Go to railway.app
2. New Project → Deploy from GitHub
3. Connect your GitHub repo
4. Railway auto-detects FastAPI
5. Add environment variables in dashboard
6. Deploy! (takes ~5 min)
7. You get URL: https://anasflow-backend.railway.app

**Frontend:**
1. Same process
2. Deploy frontend separately
3. You get URL: https://anasflow.railway.app

**Cost:** ~$5-10/month

### Option B: Vercel (Frontend) + Railway (Backend)

**Backend on Railway:**
- Same as above

**Frontend on Vercel:**
1. Go to vercel.com
2. Import GitHub repo
3. Set root directory: `frontend`
4. Add env var: `VITE_API_URL=https://your-backend-url.railway.app`
5. Deploy!

**Cost:** Free tier available!

### Option C: AWS/DigitalOcean (Advanced)

For production at scale, use:
- AWS EC2 / DigitalOcean Droplet
- RDS for PostgreSQL
- CloudFront for CDN
- Route53 for DNS

(Setup guide for this is longer - let me know if needed!)

---

## 📊 PART 5: NEXT FEATURES TO ADD

After MVP working, add these features in order:

### Week 2-3: Real-Time Monitoring
```python
# Add webhook endpoints
@app.post("/webhooks/ghl/{subaccount_id}")
async def ghl_webhook(subaccount_id: str, data: dict):
    # Receive real-time updates from GHL
    # When agent fails → create alert → send notification
    pass
```

### Week 4: Cost Tracking
```python
# Track OpenAI API costs
# Add cost calculation logic
# Show per-client breakdown
```

### Week 5: Alerts & Notifications
```python
# Email alerts (using SendGrid)
# Slack notifications
# SMS alerts (using Twilio)
```

### Week 6-7: HubSpot Integration
```python
# Add HubSpot service (similar to GHL)
# Support multiple platforms
```

### Week 8: Performance Analytics
```python
# Add analytics dashboard
# Conversion rate tracking
# Response time monitoring
```

---

## 🐛 TROUBLESHOOTING

### Problem: "ModuleNotFoundError"
```bash
# Solution: Activate virtual environment
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate  # Windows
```

### Problem: "Connection refused" to database
```bash
# Solution: Check PostgreSQL running
sudo service postgresql status  # Linux
brew services list  # Mac

# Or check DATABASE_URL in .env is correct
```

### Problem: "CORS error" in browser
```bash
# Solution: Check FRONTEND_URL in backend/.env
# Should match your frontend URL (http://localhost:5173)
```

### Problem: GHL API returns 401
```bash
# Solution: API key invalid or expired
# Get new key from GoHighLevel dashboard
```

---

## 📚 USEFUL COMMANDS

### Backend:
```bash
# Start backend
cd backend
source venv/bin/activate
uvicorn app.main:app --reload

# Run tests
pytest

# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head
```

### Frontend:
```bash
# Start frontend
cd frontend
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Database:
```bash
# Connect to database
psql anasflow

# List tables
\dt

# View users
SELECT * FROM users;

# View agents
SELECT * FROM agents;
```

---

## 🎯 CHECKLIST: Is MVP Working?

- [ ] Backend running (http://localhost:8000)
- [ ] Frontend running (http://localhost:5173)
- [ ] Can register user
- [ ] Can login
- [ ] Can connect GoHighLevel
- [ ] Can sync data
- [ ] Dashboard shows agents
- [ ] Can see agent list

If all checked → MVP DONE! 🎉

---

## 📞 GETTING HELP

### Documentation:
- FastAPI: https://fastapi.tiangolo.com
- React: https://react.dev
- Tailwind: https://tailwindcss.com
- GHL API: https://highlevel.stoplight.io

### Common Issues:
- Database connection: Check DATABASE_URL
- CORS errors: Check FRONTEND_URL in backend
- GHL API errors: Verify API key in GHL dashboard
- Port already in use: Change port or kill process

---

## 🚀 NEXT STEPS AFTER MVP

1. **Week 1-2:** Get 10 beta users testing
2. **Week 3-4:** Add real-time alerts
3. **Week 5-6:** Add cost optimization
4. **Week 7-8:** Add HubSpot integration
5. **Week 9-10:** Launch publicly!

---

## ✅ SUMMARY

You now have:
✅ Complete backend (FastAPI + PostgreSQL)
✅ Complete frontend (React + Tailwind)
✅ GoHighLevel integration
✅ User authentication
✅ Dashboard showing agents
✅ Deployment ready!

**Time to build:** 4-6 weeks full-time
**Cost to run:** $5-20/month (development)

**AB SHURU KARO!** 🚀

Questions? Confusion? Let me know!
