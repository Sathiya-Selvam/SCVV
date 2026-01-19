# 🎓 Intelligent Certificate Verification and Validation System
## Using LLMs, Image Processing, and Explainable AI

**Final-Year Academic Project** | **Viva-Ready Implementation**

---

## 📋 PROJECT OVERVIEW

This system automatically verifies uploaded certificates through **four intelligent checks**:

1. ✅ **Category Verification** - LLM/NLP-based classification
2. ✅ **Identity Verification** - Name, number, authority validation
3. ✅ **Forgery Detection** - QR code, logo, signature, tampering checks
4. ✅ **Expiry Validation** - Date extraction and rule-based validation

**Key Features**:
- 🤖 **AI-Powered**: Uses transformers and sentence embeddings
- 🔍 **Explainable**: SHAP for text, visual heatmaps for images
- 🛡️ **Secure**: Detects duplicates, tampering, forgeries
- 📊 **Dashboard**: Real-time verification results with explanations

---

## 🏗️ PROJECT STRUCTURE

```
SCVV/
├── ml_colab/              # Google Colab training notebooks
│   ├── notebooks/         # Training notebooks
│   ├── data/              # Training datasets
│   └── models/            # Exported trained models
│
├── backend/               # FastAPI backend
│   ├── app/               # Main application (routers/services/schemas/db)
│   ├── requirements.txt   # Backend dependencies
│   └── config.py          # Legacy config (we will migrate fully to app/core/settings.py)
│
├── frontend/              # React + Vite frontend
│   ├── src/               # Source code
│   ├── components/        # React components
│   └── services/          # API services
│
├── docs/                  # Documentation
├── tests/                 # Test cases
└── uploads/               # Uploaded certificates (gitignored)
```

---

## 🚀 QUICK START

### Prerequisites
- Python 3.10/3.11
- Node.js 18+
- MongoDB Community Server
- Tesseract OCR

**See [ENVIRONMENT_SETUP.md](./ENVIRONMENT_SETUP.md) for detailed installation guide.**

### Backend Setup
```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# Install dependencies
cd backend
pip install -r requirements.txt

# Run server
uvicorn app.main:app --reload
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### MongoDB Setup
1. Install MongoDB Community Server
2. Start MongoDB service
3. Connect using MongoDB Compass: `mongodb://localhost:27017`

---

## 📚 DOCUMENTATION

- **[PROJECT_ROADMAP.md](./PROJECT_ROADMAP.md)** - Complete project phases and timeline
- **[ENVIRONMENT_SETUP.md](./ENVIRONMENT_SETUP.md)** - Step-by-step installation guide
- **API Documentation** - Available at `http://localhost:8000/docs` (Swagger UI)

---

## 🧪 TESTING

```bash
# Run backend tests
cd backend
pytest

# Run frontend tests
cd frontend
npm test
```

---

## 📊 SYSTEM ARCHITECTURE

```
┌─────────────┐
│   Frontend  │ (React + Vite)
│   (React)   │
└──────┬──────┘
       │ HTTP/REST
       ▼
┌─────────────┐
│   Backend   │ (FastAPI)
│  (FastAPI)  │
└──────┬──────┘
       │
       ├──► MongoDB (Storage)
       ├──► Tesseract OCR (Text Extraction)
       ├──► OpenCV (Image Processing)
       ├──► Transformers (NLP/LLM)
       └──► SHAP/Grad-CAM (Explainability)
```

---

## 🎯 VERIFICATION PIPELINE

1. **Upload** → User uploads certificate image/PDF
2. **Preprocess** → Image enhancement, noise reduction
3. **OCR** → Extract text using Tesseract
4. **Category Check** → LLM classifies certificate type
5. **Identity Check** → Validate name, number, authority
6. **Forgery Check** → QR, logo, signature, tampering
7. **Expiry Check** → Date validation and status
8. **Explainability** → Generate SHAP values and visualizations
9. **Response** → Return JSON with all results + explanations

---

## 🔬 TECHNOLOGIES USED

### AI/ML
- **OCR**: Tesseract
- **Image Processing**: OpenCV
- **NLP**: Sentence Transformers, Transformers (Hugging Face)
- **Explainability**: SHAP, Grad-CAM

### Backend
- **Framework**: FastAPI
- **Database**: MongoDB
- **Server**: Uvicorn

### Frontend
- **Framework**: React
- **Build Tool**: Vite
- **HTTP Client**: Axios

---

## 📝 IMPLEMENTATION STATUS

- [x] Project roadmap and environment setup
- [ ] System architecture design
- [ ] Folder structure creation
- [ ] Dataset preparation
- [ ] OCR implementation
- [ ] Image preprocessing
- [ ] Category classification
- [ ] Explainable AI (SHAP)
- [ ] Identity verification
- [ ] QR code verification
- [ ] Signature & emblem verification
- [ ] Expiry validation
- [ ] Backend API integration
- [ ] Frontend UI
- [ ] Testing & documentation

---

## 👥 ACADEMIC CONTEXT

**Project Type**: Final-Year Capstone Project  
**Domain**: AI/ML, Computer Vision, NLP, Explainable AI  
**Complexity**: Advanced (4 verification modules + explainability)  
**Viva-Ready**: Yes (with complete documentation)

---

## 📄 LICENSE

Academic Project - For Educational Purposes Only

---

## 🙏 ACKNOWLEDGMENTS

- Tesseract OCR Team
- Hugging Face (Transformers)
- FastAPI Community
- React Team

---

**Last Updated**: 2024-01-20  
**Status**: Phase 1 - Foundation Complete
