# 🔧 ENVIRONMENT SETUP GUIDE
## Step-by-Step Installation for Beginners

---

## 📋 PREREQUISITES CHECKLIST

Before starting, ensure you have:
- [ ] Windows 10/11 (or macOS/Linux)
- [ ] Administrator access (for some installations)
- [ ] Internet connection
- [ ] At least 10GB free disk space

---

## 🐍 STEP 1: PYTHON INSTALLATION

### Why Python?
Python is the industry standard for AI/ML projects because:
- **Rich ML libraries**: TensorFlow, PyTorch, scikit-learn
- **Easy integration**: Works seamlessly with Tesseract, OpenCV
- **FastAPI**: Modern Python web framework
- **Community support**: Largest ML community

### Installation Steps

#### 1.1 Download Python
1. Visit: https://www.python.org/downloads/
2. Download **Python 3.10 or 3.11** (NOT 3.12 - compatibility issues)
3. Run the installer

#### 1.2 Installation Options (IMPORTANT!)
During installation, check these boxes:
- ✅ **"Add Python to PATH"** (CRITICAL!)
- ✅ **"Install pip"**
- ✅ **"Install for all users"** (optional)

#### 1.3 Verify Installation
Open **Command Prompt** or **PowerShell** and run:
```bash
python --version
# Should show: Python 3.10.x or 3.11.x

pip --version
# Should show: pip 23.x.x
```

**Common Error**: "python is not recognized"
- **Solution**: Reinstall Python with "Add to PATH" checked, or manually add Python to PATH

---

## 📦 STEP 2: NODE.JS INSTALLATION (FOR FRONTEND)

### Why Node.js?
React applications need Node.js to:
- Run development server
- Install packages (npm)
- Build production bundles

### Installation Steps

#### 2.1 Download Node.js
1. Visit: https://nodejs.org/
2. Download **LTS version** (18.x or 20.x)
3. Run the installer (default options are fine)

#### 2.2 Verify Installation
```bash
node --version
# Should show: v18.x.x or v20.x.x

npm --version
# Should show: 9.x.x or 10.x.x
```

---

## 🗄️ STEP 3: MONGODB INSTALLATION

### Why MongoDB?
- **Flexible schema**: Certificates have varying structures
- **JSON-like documents**: Natural fit for Python dictionaries
- **Scalable**: Can handle millions of records
- **Free**: Community edition is sufficient

### Installation Steps

#### 3.1 Download MongoDB
1. Visit: https://www.mongodb.com/try/download/community
2. Select:
   - **Version**: 7.0 (latest stable)
   - **Platform**: Windows
   - **Package**: MSI
3. Download and run installer

#### 3.2 Installation Options
- ✅ **"Complete" installation** (recommended)
- ✅ **"Install MongoDB as a Service"** (runs automatically)
- ✅ **"Install MongoDB Compass"** (GUI tool - helpful!)

#### 3.3 Verify Installation
1. Open **MongoDB Compass** (installed automatically)
2. Click **"Connect"** (default connection: `mongodb://localhost:27017`)
3. If it connects → MongoDB is running ✅

**Alternative Verification** (Command Line):
```bash
# Check if MongoDB service is running
# Windows: Open Services (services.msc), look for "MongoDB"
```

**Common Error**: "Cannot connect to MongoDB"
- **Solution**: Start MongoDB service manually:
  - Windows: Services → MongoDB → Start

---

## 🔍 STEP 4: TESSERACT OCR INSTALLATION

### Why Tesseract?
- **Industry standard**: Used by Google, millions of projects
- **Free & open-source**
- **High accuracy**: Trained on millions of documents
- **Multi-language**: Supports 100+ languages

### Installation Steps (Windows)

#### 4.1 Download Tesseract
1. Visit: https://github.com/UB-Mannheim/tesseract/wiki
2. Download **tesseract-ocr-w64-setup-5.x.x.exe** (latest version)
3. Run installer

#### 4.2 Installation Path (IMPORTANT!)
- **Default path**: `C:\Program Files\Tesseract-OCR`
- **Remember this path!** (We'll use it in code)

#### 4.3 Add to PATH (OPTIONAL but recommended)
1. Copy installation path: `C:\Program Files\Tesseract-OCR`
2. Add to System PATH:
   - Right-click "This PC" → Properties → Advanced System Settings
   - Environment Variables → System Variables → Path → Edit
   - Add: `C:\Program Files\Tesseract-OCR`

#### 4.4 Verify Installation
Open **Command Prompt**:
```bash
tesseract --version
# Should show: tesseract 5.x.x
```

**Common Error**: "tesseract is not recognized"
- **Solution**: Add Tesseract to PATH, or use full path in code

---

## 🐳 STEP 5: CREATE PROJECT ENVIRONMENT

### Why Virtual Environment?
- **Isolation**: Prevents package conflicts
- **Reproducibility**: Same versions for everyone
- **Clean uninstall**: Delete folder to remove everything

### Setup Steps

#### 5.1 Navigate to Project Directory
```bash
cd C:\Users\sathi\OneDrive\Desktop\SCVV
```

#### 5.2 Create Virtual Environment
```bash
python -m venv venv
```

#### 5.3 Activate Virtual Environment
**Windows (PowerShell)**:
```bash
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt)**:
```bash
venv\Scripts\activate.bat
```

**You should see `(venv)` in your prompt** ✅

#### 5.4 Upgrade pip
```bash
pip install --upgrade pip
```

---

## 📚 STEP 6: INSTALL PYTHON DEPENDENCIES

### Why These Packages?
- **FastAPI**: Modern, fast web framework
- **uvicorn**: ASGI server for FastAPI
- **pymongo**: MongoDB driver
- **pytesseract**: Python wrapper for Tesseract
- **opencv-python**: Image processing
- **transformers**: Hugging Face transformers (LLM)
- **sentence-transformers**: Sentence embeddings
- **shap**: Explainable AI for text
- **Pillow**: Image manipulation
- **python-multipart**: File uploads

### Installation Command
```bash
# Make sure venv is activated!
pip install fastapi uvicorn[standard] pymongo pytesseract opencv-python transformers sentence-transformers shap Pillow python-multipart scikit-learn pandas numpy requests python-dateutil
```

**Installation time**: 5-10 minutes (depends on internet speed)

---

## ⚛️ STEP 7: SETUP FRONTEND (REACT + VITE)

### Why Vite?
- **Fast**: Instant server start, hot module replacement
- **Modern**: Uses ES modules, optimized builds
- **Simple**: Less configuration than Create React App

### Setup Steps

#### 7.1 Navigate to Frontend Directory
```bash
cd frontend
```

#### 7.2 Create React App with Vite
```bash
npm create vite@latest . -- --template react
```

#### 7.3 Install Dependencies
```bash
npm install
npm install axios react-router-dom
```

---

## 🧪 STEP 8: VERIFY INSTALLATION

### Test Python Packages
```bash
python -c "import fastapi; print('FastAPI OK')"
python -c "import cv2; print('OpenCV OK')"
python -c "import pytesseract; print('Tesseract OK')"
python -c "import pymongo; print('MongoDB OK')"
python -c "import transformers; print('Transformers OK')"
python -c "import shap; print('SHAP OK')"
```

### Test Node.js
```bash
cd frontend
npm run dev
# Should start dev server on http://localhost:5173
```

---

## 🔧 STEP 9: CONFIGURATION FILES

### Create `.env` file (for backend)
Create `backend/.env`:
```env
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=certificate_verification
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe
MODEL_PATH=./ml_colab/models
UPLOAD_DIR=./uploads
```

### Create `requirements.txt` (for backend)
We'll create this in Step 3 (folder structure)

---

## ✅ FINAL CHECKLIST

Before proceeding to Step 2, verify:

- [ ] Python 3.10/3.11 installed and in PATH
- [ ] Node.js 18+ installed
- [ ] MongoDB installed and running
- [ ] Tesseract OCR installed
- [ ] Virtual environment created and activated
- [ ] All Python packages installed successfully
- [ ] Frontend dependencies installed
- [ ] MongoDB Compass connects successfully

---

## 🆘 TROUBLESHOOTING

### Issue: "pip install" fails
**Solution**: Upgrade pip first: `python -m pip install --upgrade pip`

### Issue: OpenCV installation fails
**Solution**: Install pre-built wheel: `pip install opencv-python-headless`

### Issue: Tesseract not found in Python
**Solution**: Set path in code: `pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'`

### Issue: MongoDB connection refused
**Solution**: 
1. Check if MongoDB service is running
2. Verify port 27017 is not blocked by firewall

### Issue: npm install fails
**Solution**: Clear cache: `npm cache clean --force`, then retry

---

## 📖 NEXT STEPS

After completing environment setup:
1. ✅ Proceed to **Step 2: System Architecture**
2. ✅ Then **Step 3: Folder Structure**
3. ✅ Then begin implementation

---

**Last Updated**: 2024-01-20
**Status**: Ready for Step 2
