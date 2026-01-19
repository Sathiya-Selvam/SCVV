# 🔌 Step 4j: Backend API Integration (FastAPI) - Complete Guide

---

## 🎯 Why Backend API Integration is Critical

### Academic Reason (Viva-Ready)
- **Shows full-stack skills**: REST API design, FastAPI usage
- **Demonstrates integration**: All modules working together
- **Proves deployment readiness**: Production-ready API structure

### Industry Reason
- **Real-world requirement**: All systems need APIs
- **Frontend integration**: APIs enable frontend-backend communication
- **Swagger documentation**: Auto-generated API docs (great for viva)

---

## 📋 What We Built

### 1. **Pydantic Schemas** (`backend/app/schemas/certificate.py`)
- ✅ Request/response models
- ✅ Data validation
- ✅ Auto-generated API documentation

### 2. **API Router** (`backend/app/routers/certificates.py`)
- ✅ `POST /api/v1/certificates/verify` - Main verification endpoint
- ✅ `GET /api/v1/certificates/{certificate_id}` - Get result by ID
- ✅ `GET /api/v1/certificates/{certificate_id}/evidence/{filename}` - Get evidence images
- ✅ `GET /api/v1/certificates/history/list` - Get verification history

### 3. **Orchestrator Service** (`backend/app/services/orchestrator.py`)
- ✅ Runs complete verification pipeline
- ✅ Aggregates all check results
- ✅ Calculates risk score
- ✅ Determines overall status
- ✅ Stores results in MongoDB

### 4. **File Handler Service** (`backend/app/services/file_handler.py`)
- ✅ File validation
- ✅ File upload handling
- ✅ Security checks

### 5. **Main Application** (`backend/app/main.py`)
- ✅ FastAPI app with CORS
- ✅ Router integration
- ✅ MongoDB connection lifecycle
- ✅ Health check endpoint

---

## 🔧 Key Concepts Explained

### FastAPI Router Pattern
**Why routers?**
- **Modularity**: Separate endpoints by domain
- **Maintainability**: Easy to add new endpoints
- **Testing**: Test routers independently

**Structure:**
- `routers/certificates.py` - Certificate-related endpoints
- `routers/__init__.py` - Package initialization

### Pydantic Schemas
**Why Pydantic?**
- **Validation**: Automatic request/response validation
- **Documentation**: Auto-generates API docs
- **Type safety**: Catches errors at runtime

**Benefits:**
- FastAPI uses schemas for Swagger UI
- Automatic validation (400 errors for invalid data)
- Type hints for IDE support

### Orchestrator Pattern
**Why orchestrator?**
- **Centralized logic**: All pipeline steps in one place
- **Testable**: Easy to test complete pipeline
- **Maintainable**: Changes in one place

**Pipeline steps:**
1. OCR extraction
2. Field extraction
3. Category verification
4. Identity verification
5. Forgery detection (QR, logo, signature)
6. Expiry validation
7. Risk score calculation
8. MongoDB storage

### Risk Score Calculation
**Formula (from architecture):**
- Category mismatch: +40
- Identity fail: +30
- Duplicate/impersonation: +25
- Tampering: +35
- QR invalid: +25
- Logo missing/low: +15
- Signature missing/low: +15
- Expired: +40
- Renewal required: +20

**Status determination:**
- `verified`: risk_score < 25 AND no hard fails
- `warning`: 25 <= risk_score < 60 OR soft failures
- `rejected`: risk_score >= 60 OR hard fails

---

## 🧪 Testing Methods

### Test 1: Health Check
```bash
curl http://localhost:8000/health
# Should return: {"status": "ok", "message": "..."}
```

### Test 2: Verify Certificate (using curl)
```bash
curl -X POST "http://localhost:8000/api/v1/certificates/verify" \
  -F "file=@path/to/certificate.png" \
  -F "selected_category=community"
```

### Test 3: Get Result by ID
```bash
curl http://localhost:8000/api/v1/certificates/{certificate_id}
```

### Test 4: Swagger UI
```bash
# Start server: uvicorn app.main:app --reload
# Open browser: http://localhost:8000/docs
# Test endpoints interactively
```

### Test 5: Python Client
```python
import requests

# Verify certificate
files = {"file": open("certificate.png", "rb")}
data = {"selected_category": "community"}
response = requests.post("http://localhost:8000/api/v1/certificates/verify", files=files, data=data)
result = response.json()
print(result["overall_status"])
print(result["risk_score"])
```

---

## ⚠️ Common Mistakes

### Mistake 1: Not Handling File Validation
- ❌ **Wrong**: Accepting any file without validation
- ✅ **Correct**: Validate file type, size before processing

### Mistake 2: Not Handling Errors Gracefully
- ❌ **Wrong**: Letting exceptions crash the API
- ✅ **Correct**: Catch exceptions, return proper HTTP errors

### Mistake 3: Not Storing Results
- ❌ **Wrong**: Only returning results, not storing
- ✅ **Correct**: Store in MongoDB for history and audit trail

---

## 📊 API Endpoints Summary

### 1. POST /api/v1/certificates/verify
**Purpose**: Upload and verify certificate

**Request**:
- `file`: Image/PDF file
- `selected_category`: Category string

**Response**: Complete verification result

### 2. GET /api/v1/certificates/{certificate_id}
**Purpose**: Get stored verification result

**Response**: Same structure as verify endpoint

### 3. GET /api/v1/certificates/{certificate_id}/evidence/{filename}
**Purpose**: Get evidence images (overlay, heatmap)

**Response**: Image file

### 4. GET /api/v1/certificates/history/list
**Purpose**: Get recent verification history

**Query params**: `limit` (default: 20)

**Response**: List of recent results

---

## 📚 Academic Presentation Tips

### In Your Report
1. **API Design**: REST principles, endpoint design
2. **FastAPI**: Why FastAPI, auto-documentation
3. **Orchestrator**: Pipeline orchestration, risk scoring
4. **MongoDB Integration**: Data storage, audit trail
5. **Error Handling**: HTTP status codes, error messages

### In Viva
- **Q**: "Why FastAPI?"
  - **A**: "FastAPI provides automatic API documentation (Swagger UI), type validation with Pydantic, and async support. It's modern, fast, and perfect for ML APIs."

- **Q**: "How do you combine all verification checks?"
  - **A**: "The orchestrator runs all checks in sequence, aggregates results, calculates a risk score using a transparent formula, and determines overall status based on risk score and hard fail flags."

- **Q**: "How do you handle errors?"
  - **A**: "We validate inputs (file type, size), catch exceptions, and return appropriate HTTP status codes (400 for bad request, 404 for not found, 500 for server errors)."

---

## ✅ Completion Checklist

- [x] Pydantic schemas created
- [x] API router created
- [x] Orchestrator service created
- [x] File handler service created
- [x] Main app updated (CORS, routers)
- [x] MongoDB integration complete
- [x] Documentation written
- [ ] **YOU**: Start FastAPI server
- [ ] **YOU**: Test endpoints using Swagger UI
- [ ] **YOU**: Verify MongoDB storage works
- [ ] **YOU**: Test with sample certificates

---

## 🚀 Next Steps

After completing Step 4j:
1. ✅ Start FastAPI server: `uvicorn app.main:app --reload`
2. ✅ Test endpoints using Swagger UI (`http://localhost:8000/docs`)
3. ✅ Verify MongoDB storage
4. ✅ Proceed to **Step 4k: Frontend UI (React + Vite)**

---

**Status**: ✅ Step 4j Complete  
**Next**: Step 4k - Frontend UI (React + Vite)  
**Estimated Time**: 3-4 hours (testing + frontend development)

---

**Last Updated**: 2024-01-20
