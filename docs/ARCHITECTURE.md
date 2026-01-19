# 🏗️ Step 2: System Architecture (Module-wise)
## Intelligent Certificate Verification and Validation System using LLMs, Image Processing, and Explainable AI

---

## 1) Why we do “Architecture before Code” (academic + industry reason)

**Academic reason (viva-ready):**
- A final-year project is evaluated on **design thinking**, not only coding.
- Architecture shows you understand **problem decomposition** (how the big system becomes smaller modules).
- It proves you can explain **data flow** and **decision logic**.

**Industry reason:**
- Prevents rework when modules depend on each other (OCR → NLP → rules → database).
- Makes the system maintainable (modules are testable independently).
- Helps plan deployment (what runs in Colab vs local backend).

---

## 2) High-level system overview (end-to-end)

### 2.1 Components
- **Frontend (React + Vite)**: Upload certificate, choose category, view results dashboard.
- **Backend (FastAPI)**: Receives file, runs verification pipeline, stores results in MongoDB.
- **Database (MongoDB)**: Stores extracted fields, verification results, history, hashes for duplicates.
- **AI/ML artifacts (exported from Google Colab)**:
  - Text model for category classification
  - Label encoder / mapping
  - Explainability utilities (SHAP configs)
  - Image model (optional for Grad-CAM; or use CV heatmaps if CNN is not trained yet)

### 2.2 Separation: Training vs Deployment (mandatory)
- **Training (Google Colab)**:
  - Dataset preparation + augmentation
  - Train category classifier (embeddings/transformer)
  - Train or configure image model for emblem/signature/tamper heatmaps (Grad-CAM)
  - Export models into `ml_colab/models/`
- **Deployment (local backend)**:
  - Load exported models
  - Run inference + rule checks
  - Provide REST APIs to frontend

---

## 3) Verification pipeline (the 4 required checks)

Your system must output results for **four checks**, each with a status and explanation.

### 3.1 Check 1 — Category Verification (OCR + NLP/LLM)
**Goal:** Confirm the uploaded certificate belongs to the user-selected category.

**Inputs:**
- User-selected category (e.g., `community`)
- Extracted OCR text (from preprocessing + OCR)

**Processing:**
- Convert OCR text → vector representation (sentence embeddings or transformer)
- Predict category + confidence
- Compare predicted vs user-selected category

**Outputs (must include explainability):**
- `status`: `correct` / `wrong`
- `predicted_category`, `confidence`
- `explanation`: SHAP top words / keywords influencing decision

---

### 3.2 Check 2 — Authorized User & Identity Verification (rules + similarity + DB)
**Goal:** Verify name, certificate number, issuing authority; detect duplicates/impersonation.

**Inputs:**
- OCR-extracted fields: `name`, `certificate_number`, `issuing_authority`
- Database records (previous uploads)

**Processing:**
- **Rule checks**:
  - certificate number format by category
  - authority whitelist by category
- **Similarity checks**:
  - name similarity score (fuzzy match)
  - authority fuzzy match
- **Duplicate detection**:
  - same certificate number already exists
  - similar name + same number (impersonation risk)
  - document hash duplicate (same file re-upload)

**Outputs:**
- `status`: `pass` / `fail` / `warning`
- match scores + reasons (e.g., “authority not in whitelist”)

---

### 3.3 Check 3 — Originality & Forgery Detection (CV + QR + logo/signature + tamper)
**Goal:** Detect likely forged or edited documents.

**Sub-checks:**
1) **QR verification**
   - Detect QR region, decode payload
   - Validate payload format (and demo checksum/signature)
2) **Logo/Emblem verification**
   - Detect presence of expected emblem for the authority/category
   - Template/feature match score + bounding box
3) **Signature verification**
   - Detect signature region and compare with reference template(s)
4) **Tampering detection**
   - Highlight suspicious regions (noise/compression artifacts)

**Explainable AI requirement (image):**
- Provide **visual evidence**:
  - QR bounding box
  - Logo bounding box
  - Signature bounding box
  - Tamper heatmap overlay
- If using a CNN model for “tampered vs clean”, use **Grad-CAM heatmaps**.
  - If not trained yet, still return OpenCV-based heatmaps now; Grad-CAM is introduced during ML training phase.

---

### 3.4 Check 4 — Expiry & Validity Check (OCR date extraction + rules engine)
**Goal:** Extract issue/expiry dates and apply certificate-type rules.

**Inputs:**
- OCR text + extracted date fields
- Category-specific validity rules (policy)

**Processing:**
- Parse dates robustly (multiple formats)
- Validate:
  - issue_date not in future
  - expiry_date after issue_date
- Rule engine:
  - license: renewal required / expired based on duration
  - income: typically 1 year validity (example rule)
  - birth/community: often no expiry (rules still check issue date plausibility)

**Outputs:**
- `status`: `valid` / `expired` / `renewal_required` / `invalid`
- explanation: which rule fired

---

## 4) Module-wise architecture (backend internal design)

### 4.1 Core backend modules (what each module owns)

**A) Input & File Handling**
- Validate file type/size, store upload, create `certificate_id`
- Convert PDF to images if needed

**B) Image Preprocessing (OpenCV)**
- Denoise, threshold, deskew, resize, contrast enhancement
- Output: clean image(s) for OCR + CV checks

**C) OCR Service (Tesseract)**
- Extract raw text + (optional) word bounding boxes
- Output: `ocr_text`, `ocr_confidence`, `layout_data`

**D) Field Extraction Service**
- Extract: name, certificate number, authority, issue/expiry dates
- Uses regex + heuristics (later can upgrade to NER)

**E) Category Classifier Service (LLM/NLP)**
- Load exported model artifacts
- Predict category + confidence
- Output explanation inputs for SHAP

**F) Explainability Service**
- SHAP for text (top influential tokens)
- Image explanation (Grad-CAM heatmap for CNN OR CV heatmaps)

**G) Identity Verification Service**
- Rules + similarity + DB checks for duplicates/impersonation

**H) Forgery Detection Service**
- QR decode/validate
- Logo/emblem detection
- Signature verification
- Tampering detection

**I) Validity Rules Engine**
- Applies category-specific validity logic

**J) Persistence Layer (MongoDB)**
- Save uploads metadata, extracted fields, verification results, evidence paths

**K) Orchestrator / Pipeline Runner**
- Runs modules in order
- Aggregates per-check outputs
- Produces final decision: `verified` / `rejected` / `warning`

---

## 5) Data flow (sequence diagram in words)

1. User selects category + uploads file in frontend
2. Frontend calls backend: `POST /api/v1/certificates/verify`
3. Backend:
   - stores file → assigns `certificate_id`
   - preprocess image(s)
   - OCR extract text
   - extract fields (name/number/authority/dates)
   - run category verification + SHAP explanation
   - run identity verification (rules + DB)
   - run forgery checks (QR/logo/signature/tamper) + evidence images
   - run expiry/validity rules
   - compute overall decision
   - store full result in MongoDB
4. Backend returns JSON with:
   - results of 4 checks
   - explanations + evidence paths
5. Frontend shows dashboard

---

## 6) Database design (MongoDB collections)

### 6.1 Collection: `certificates`
**Why:** Stores one document per uploaded certificate (central record).

**Fields (proposed):**
- `_id` (ObjectId)
- `certificate_id` (UUID string)
- `uploaded_by` (optional user id; for academic demo can be “anonymous”)
- `original_filename`, `file_type`, `file_path`
- `file_hash_sha256` (for duplicate detection)
- `selected_category`
- `created_at`

### 6.2 Collection: `extracted_fields`
**Why:** Keep extracted fields separated for easier reprocessing and analytics.

**Fields (proposed):**
- `certificate_id`
- `ocr_text`
- `name`
- `certificate_number`
- `issuing_authority`
- `issue_date`, `expiry_date`
- `extraction_confidence` (optional)
- `created_at`

### 6.3 Collection: `verification_results`
**Why:** Stores the detailed decisions + explanations (audit trail).

**Fields (proposed):**
- `certificate_id`
- `category_verification` { status, predicted_category, confidence, explanation, shap_top_tokens }
- `identity_verification` { status, checks..., duplicate_flags }
- `forgery_detection` { qr, logo, signature, tamper, evidence_paths }
- `expiry_check` { status, issue_date, expiry_date, rule_fired }
- `overall_status` (`verified`/`rejected`/`warning`)
- `risk_score` (0–100)
- `created_at`

---

## 7) API architecture (REST endpoints)

### 7.1 Why REST + FastAPI?
- REST is standard for frontend-backend integration.
- FastAPI gives automatic Swagger docs: `GET /docs` (great for viva).

### 7.2 Proposed endpoints (v1)
- `POST /api/v1/certificates/verify`
  - Input: file + selected_category
  - Output: full verification JSON
- `GET /api/v1/certificates/{certificate_id}`
  - Output: stored certificate metadata + latest result
- `GET /api/v1/certificates/{certificate_id}/evidence/{filename}`
  - Output: image evidence file (heatmap/bounding boxes)
- `GET /api/v1/history`
  - Output: recent verification runs

---

## 8) Explainability design (what we must show)

### 8.1 Text explainability (SHAP)
**Output requirements:**
- top influential words/tokens (positive/negative)
- short natural language explanation:
  - “Predicted community because tokens ‘community’, ‘residence’, ‘district’ contributed most.”

### 8.2 Image explainability (Grad-CAM or CV overlays)
**Output requirements:**
- heatmap overlay image path (PNG)
- bounding boxes for QR/logo/signature if detected
- confidence scores per detection

**Important academic note:**
Grad-CAM requires a CNN-like model. We will implement:
1) **CV overlays immediately** (works with OpenCV template/feature matching)
2) **Grad-CAM in training phase** when we train/fine-tune an image classifier (tamper/clean or logo present)

---

## 9) Security, ethics, and limitations (viva-critical)

### 9.1 Security
- Store only necessary data (avoid storing personal data if possible)
- Hash documents (SHA-256) for duplicates instead of storing raw copies forever
- Add rate limits later (future enhancement)

### 9.2 Ethics & privacy
- Certificates contain sensitive data (PII)
- Use anonymized/synthetic data for training
- Provide disclaimer: “For academic use; not a legal authority”

### 9.3 Known limitations (honest final-year standard)
- OCR errors can affect downstream decisions
- Template-based logo/signature checks can fail with low-quality scans
- QR authenticity depends on having a trusted issuer verification mechanism

---

## 10) Testing strategy (module-wise)

**Why module-wise testing:** If the full pipeline fails, you must know which module caused it.

- **OCR tests:** Same image → check text contains expected keywords
- **Category tests:** Known category text → correct prediction
- **Identity tests:** invalid number format → fail with clear reason
- **QR tests:** missing QR → warning; invalid payload → fail
- **Expiry tests:** expired dates → expired status

---

## 11) What will be implemented next (Step 3 preview)

Step 3 will finalize a **clean, enforced folder structure** (frontend + backend + ml_colab), and we will start implementing the pipeline in the required order:
`dataset → OCR → preprocessing → classification → SHAP → identity → QR → logo/signature → expiry → APIs → UI`.

---

## 12) Decision policy (how we compute final status)

### 12.1 Why we need a decision policy
If each check returns a result, you still need a **consistent rule** to decide:
- what counts as “Verified”
- what counts as “Rejected”
- what counts as “Warning”

This is important for viva because panels ask: **“How do you combine outputs?”**

### 12.2 Simple, explainable risk scoring (0–100)
We will compute a `risk_score` by adding penalties:
- **Category mismatch**: +40
- **Identity fail** (invalid number/authority, strong mismatch): +30
- **Duplicate/impersonation flags**: +25
- **Forgery signals**:
  - tampering detected: +35
  - QR invalid: +25
  - logo missing/low score: +15
  - signature missing/low score: +15
- **Expiry**:
  - expired: +40
  - renewal required: +20

### 12.3 Final mapping (transparent)
- `verified` if `risk_score < 25` AND no “hard fail” flags
- `warning` if `25 <= risk_score < 60` OR only soft failures (e.g., QR missing)
- `rejected` if `risk_score >= 60` OR any hard fail:
  - category mismatch
  - tampering detected
  - expiry = expired

**Note:** This policy is intentionally explainable (rule-based) so you can defend it easily in viva.

