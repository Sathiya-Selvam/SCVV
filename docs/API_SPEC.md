# 🔌 API Specification (Draft for Step 2)
## Why this document exists
In a final-year project, you must be able to answer: **“What does your system expose, and how does the frontend consume it?”**
This API spec becomes your **contract** between frontend and backend.

---

## 1) Base conventions
- **Base URL (local)**: `http://localhost:8000`
- **API versioning**: `/api/v1/...` (industry practice)
- **Content type**: `multipart/form-data` for file upload endpoints
- **All responses**: JSON
- **Timestamps**: ISO 8601 (`2026-01-19T10:30:00Z`)

---

## 2) Endpoint: Verify certificate (single-shot pipeline)

### `POST /api/v1/certificates/verify`
**Purpose:** Upload a certificate and run the full pipeline (OCR → checks → explanations).

**Request (multipart/form-data):**
- `file` (required): certificate image/PDF
- `selected_category` (required): string (example: `community`)

**Response (200 OK):**
- `certificate_id`: string UUID
- `selected_category`: string
- `extracted_fields`: object
- `checks`: object containing 4 checks
- `overall_status`: `verified|rejected|warning`
- `risk_score`: 0–100

**Response example (shape):**
```json
{
  "certificate_id": "f7c2d5d1-8c87-4f1c-a3a5-8c2f4a4a0d4d",
  "selected_category": "community",
  "extracted_fields": {
    "name": "RAVI KUMAR",
    "certificate_number": "COM-2023-00192",
    "issuing_authority": "District Collector Office",
    "issue_date": "2023-06-01",
    "expiry_date": null
  },
  "checks": {
    "category_verification": {
      "status": "correct",
      "predicted_category": "community",
      "confidence": 0.93,
      "explanation": "Top words: community, residence, district",
      "shap": {
        "top_tokens": [
          {"token": "community", "value": 0.18},
          {"token": "district", "value": 0.12}
        ]
      }
    },
    "identity_verification": {
      "status": "pass",
      "checks": {
        "certificate_number_format_valid": true,
        "issuing_authority_in_whitelist": true,
        "duplicate_certificate_number": false
      },
      "explanation": "All identity checks passed."
    },
    "forgery_detection": {
      "status": "warning",
      "qr": {"detected": false, "valid": null, "explanation": "QR not found."},
      "logo": {"detected": true, "score": 0.81, "bbox": [120, 80, 260, 220]},
      "signature": {"detected": true, "score": 0.74, "bbox": [900, 1200, 1180, 1330]},
      "tamper": {"tampered": false, "score": 0.08},
      "evidence": {
        "overlay_image": "/api/v1/certificates/f7c2d.../evidence/overlay.png",
        "tamper_heatmap": "/api/v1/certificates/f7c2d.../evidence/tamper_heatmap.png"
      }
    },
    "expiry_check": {
      "status": "valid",
      "rule_fired": "community_no_expiry",
      "explanation": "Community certificates do not expire under configured rules."
    }
  },
  "overall_status": "verified",
  "risk_score": 18,
  "created_at": "2026-01-19T10:30:00Z"
}
```

**Common errors:**
- `400`: unsupported file type
- `413`: file too large
- `422`: missing `selected_category`

---

## 3) Endpoint: Get result by certificate_id

### `GET /api/v1/certificates/{certificate_id}`
**Purpose:** Retrieve stored verification result (for history + refresh).

**Response (200 OK):** Same JSON structure as verify.

---

## 4) Endpoint: Evidence file (image overlays)

### `GET /api/v1/certificates/{certificate_id}/evidence/{filename}`
**Purpose:** Serve evidence images (overlay/heatmap).

**Response:** Image file bytes (`image/png`).

---

## 5) Endpoint: History

### `GET /api/v1/history?limit=20`
**Purpose:** Show recent verification runs in UI.

**Response (200 OK):**
```json
{
  "items": [
    {
      "certificate_id": "uuid",
      "selected_category": "community",
      "overall_status": "verified",
      "risk_score": 18,
      "created_at": "2026-01-19T10:30:00Z"
    }
  ]
}
```

