# ✅ System Verification Checklist

## Prerequisites Check

### 1. Python Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Node.js Dependencies
```bash
cd frontend
npm install
```

### 3. MongoDB (Optional for basic testing)
- MongoDB should be running on `localhost:27017`
- Or modify `backend/app/core/settings.py` to use a different connection

### 4. Tesseract OCR
- Windows: Install from https://github.com/UB-Mannheim/tesseract/wiki
- Ensure it's in PATH or update `backend/app/core/settings.py`

## Model Files Check

Ensure these files exist:
- `ml_colab/models/category_classifier.pkl` (or `classifier.pkl`)
- `ml_colab/models/label_encoder.pkl`
- `ml_colab/exports/dataset.zip`

If `category_classifier.pkl` doesn't exist, copy from `classifier.pkl`:
```powershell
Copy-Item ml_colab/models/classifier.pkl ml_colab/models/category_classifier.pkl
```

## Running the System

### Step 1: Start Backend
```bash
cd backend
uvicorn app.main:app --reload
```
Backend will run on: http://localhost:8000
API docs: http://localhost:8000/docs

### Step 2: Start Frontend (in another terminal)
```bash
cd frontend
npm run dev
```
Frontend will run on: http://localhost:5173

### Step 3: Test the System
1. Open http://localhost:5173 in browser
2. Upload a certificate image (or use sample_certificate.png)
3. Select category (e.g., "community")
4. Click "Verify Certificate"
5. View results dashboard

## Quick Test via API

```bash
# Health check
curl http://localhost:8000/health

# Verify certificate (using curl)
curl -X POST "http://localhost:8000/api/v1/certificates/verify" \
  -F "file=@sample_certificate.png" \
  -F "selected_category=community"
```

## Expected Output

The system should return JSON with:
- `certificate_id`: UUID
- `overall_status`: "verified", "rejected", or "warning"
- `risk_score`: 0-100
- `checks`: All 4 verification checks
- `extracted_fields`: Name, certificate number, etc.

## Troubleshooting

### Backend won't start
- Check Python version (3.8+)
- Install dependencies: `pip install -r backend/requirements.txt`
- Check MongoDB connection (if using database features)

### Frontend won't start
- Check Node.js version (18+)
- Install dependencies: `npm install`
- Check if backend is running

### Models not loading
- Ensure model files exist in `ml_colab/models/`
- Check file names match what code expects
- Check `backend/app/core/settings.py` for model path

### OCR not working
- Install Tesseract OCR
- Update path in `backend/app/core/settings.py`
- Check file permissions

## Final Confirmation

When all modules are working:
✅ Backend API responds on http://localhost:8000
✅ Frontend UI loads on http://localhost:5173
✅ Certificate upload works
✅ Verification results display correctly
✅ All 4 checks show results
✅ JSON responses are valid

**Project run successfully. Frontend, backend, and AI modules working.**
