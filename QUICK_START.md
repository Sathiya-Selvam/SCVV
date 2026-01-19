# 🚀 QUICK START GUIDE
## Get Started in 5 Minutes

---

## ⚡ FASTEST PATH TO RUNNING SYSTEM

### Step 1: Install Prerequisites (30 minutes)
Follow `ENVIRONMENT_SETUP.md` to install:
- Python 3.10/3.11
- Node.js 18+
- MongoDB
- Tesseract OCR

### Step 2: Verify Installation (2 minutes)
```bash
python verify_setup.py
```

### Step 3: Setup Backend (5 minutes)
```bash
# Create virtual environment
python -m venv venv

# Activate (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Install dependencies
cd backend
pip install -r requirements.txt

# Copy environment file
copy .env.example .env
# Edit .env and update TESSERACT_PATH

# Run server
uvicorn app.main:app --reload
```

### Step 4: Setup Frontend (3 minutes)
```bash
# In new terminal
cd frontend
npm install
npm run dev
```

### Step 5: Access System
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

---

## 📚 DOCUMENTATION ORDER

1. **Start Here**: `README.md` - Project overview
2. **Setup**: `ENVIRONMENT_SETUP.md` - Installation guide
3. **Planning**: `PROJECT_ROADMAP.md` - Complete roadmap
4. **Architecture**: `docs/ARCHITECTURE.md` - System design (Step 2)

---

## 🆘 TROUBLESHOOTING

### "Python not found"
→ Reinstall Python with "Add to PATH" checked

### "MongoDB connection failed"
→ Start MongoDB service: Services → MongoDB → Start

### "Tesseract not found"
→ Update `backend/config.py` with your Tesseract path

### "Module not found"
→ Activate virtual environment: `venv\Scripts\activate`

---

## ✅ CHECKLIST

- [ ] Python installed
- [ ] Node.js installed
- [ ] MongoDB installed and running
- [ ] Tesseract installed
- [ ] Virtual environment created
- [ ] Backend dependencies installed
- [ ] Frontend dependencies installed
- [ ] `.env` file configured
- [ ] `verify_setup.py` passes all checks

---

**Ready?** Proceed to Step 2: System Architecture!
