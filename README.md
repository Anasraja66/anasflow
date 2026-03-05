# 🚀 AnasFlow MVP

**One Dashboard for ALL Your AI Agents**

Manage GoHighLevel, HubSpot, and custom chatbots from a single, unified platform.

---

## 📖 What is AnasFlow?

AnasFlow helps marketing agencies manage 100+ AI chatbots across multiple platforms:
- ✅ **Unified Dashboard** - See all agents in one place
- ✅ **Real-Time Monitoring** - Get instant alerts when agents fail  
- ✅ **Cost Tracking** - Know exactly which client costs what
- ✅ **Performance Analytics** - Compare and optimize agent performance
- ✅ **Multi-Platform** - GoHighLevel, HubSpot, custom bots, all supported

---

## 🎯 Problem We Solve

Marketing agencies managing 30-50 clients have:
- 150-300 AI agents running
- Spread across GoHighLevel, HubSpot, custom platforms
- 4 hours/day wasted checking different dashboards
- $6,500/month in AI costs (can't track breakdown!)
- Agent failures discovered hours too late

**AnasFlow fixes this!**

---

## 🛠️ Tech Stack

**Backend:**
- Python 3.11
- FastAPI (web framework)
- PostgreSQL (database)
- JWT authentication
- GoHighLevel API integration

**Frontend:**
- React 18
- Vite (build tool)
- Tailwind CSS (styling)
- Recharts (graphs)
- Axios (API client)

**Deployment:**
- Railway.app (backend + database)
- Vercel (frontend)

---

## 🚀 Quick Start

### Option 1: Automatic Setup (Recommended!)

```bash
# Clone repo
git clone https://github.com/yourusername/anasflow-mvp.git
cd anasflow-mvp

# Run setup script
./quick-start.sh

# Follow on-screen instructions!
```

### Option 2: Manual Setup

See **[SETUP_GUIDE.md](./SETUP_GUIDE.md)** for detailed instructions.

---

## 📁 Project Structure

```
anasflow-mvp/
├── backend/              # Python FastAPI backend
│   ├── app/
│   │   ├── main.py      # API routes
│   │   ├── models.py    # Database models
│   │   ├── database.py  # DB connection
│   │   ├── auth.py      # Authentication
│   │   └── ghl_service.py # GoHighLevel integration
│   └── requirements.txt
│
├── frontend/            # React frontend
│   ├── src/
│   │   ├── components/  # React components
│   │   ├── pages/      # Page components
│   │   └── services/   # API services
│   └── package.json
│
├── SETUP_GUIDE.md      # Detailed setup instructions
├── quick-start.sh      # Automatic setup script
└── README.md           # This file!
```

---

## 🧪 Testing

Once setup is complete:

1. **Start backend:**
   ```bash
   cd backend
   source venv/bin/activate
   uvicorn app.main:app --reload
   ```

2. **Start frontend (new terminal):**
   ```bash
   cd frontend
   npm run dev
   ```

3. **Open browser:**
   - Frontend: http://localhost:5173
   - API docs: http://localhost:8000/docs

4. **Test flow:**
   - Register account
   - Login
   - Connect GoHighLevel
   - Sync data
   - View dashboard!

---

## 📊 Features (MVP v0.1)

### ✅ Completed:
- [x] User registration & authentication
- [x] JWT-based security
- [x] GoHighLevel API integration
- [x] Platform connection management
- [x] Sub-account (client) syncing
- [x] Agent discovery & tracking
- [x] Basic dashboard with stats
- [x] Agent list view

### 🚧 In Progress:
- [ ] Real-time webhook alerts
- [ ] Cost tracking per client
- [ ] Performance analytics
- [ ] HubSpot integration
- [ ] Custom bot SDK

### 📅 Planned:
- [ ] Email/Slack/SMS alerts
- [ ] AI-powered cost optimization
- [ ] Agent cloning & templates
- [ ] White-label reporting
- [ ] Mobile app

---

## 🚀 Deployment

### Development:
```bash
# Backend: http://localhost:8000
# Frontend: http://localhost:5173
```

### Production (Railway + Vercel):
1. Push code to GitHub
2. Deploy backend on Railway.app
3. Deploy frontend on Vercel
4. Update environment variables
5. Done! 🎉

See **[SETUP_GUIDE.md](./SETUP_GUIDE.md)** Section 4 for details.

---

## 📚 Documentation

- **[SETUP_GUIDE.md](./SETUP_GUIDE.md)** - Complete setup instructions
- **API Docs** - http://localhost:8000/docs (when running)
- **[GoHighLevel API](https://highlevel.stoplight.io/)** - GHL documentation
- **[FastAPI Docs](https://fastapi.tiangolo.com)** - FastAPI framework
- **[React Docs](https://react.dev)** - React documentation

---

## 🐛 Troubleshooting

### Backend won't start:
- Check virtual environment is activated
- Verify DATABASE_URL in .env is correct
- Ensure PostgreSQL is running

### Frontend won't start:
- Run `npm install` in frontend directory
- Check Node.js version (need 18+)

### Can't connect to GoHighLevel:
- Verify API key in GoHighLevel dashboard
- Check GHL_API_BASE_URL in .env

### Database errors:
- Run migrations: `alembic upgrade head`
- Check PostgreSQL connection

See **[SETUP_GUIDE.md](./SETUP_GUIDE.md)** for more troubleshooting.

---

## 🤝 Contributing

This is an MVP for internal use. Not accepting external contributions yet.

---

## 📄 License

Proprietary - All rights reserved.

---

## 👨‍💻 Author

**Anas**
- Company: AnasFlow
- Email: anas@anasflow.com

---

## 🙏 Acknowledgments

- FastAPI for amazing web framework
- GoHighLevel for API access
- Railway.app for easy deployment
- The entire open-source community!

---

## 📞 Support

Questions? Issues?
- Email: support@anasflow.com
- Documentation: [SETUP_GUIDE.md](./SETUP_GUIDE.md)

---

**Built with ❤️ by Anas**

*"Simplifying AI agent management, one dashboard at a time."*
