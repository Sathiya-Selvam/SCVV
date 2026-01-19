"""
Pydantic Schemas for Certificate Verification API

Why Pydantic schemas:
- Academic: Shows understanding of data validation and type safety
- Industry: Pydantic is industry standard for FastAPI (automatic validation, docs)
"""

from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel, Field


class CategoryVerificationResult(BaseModel):
    """Category verification result schema."""
    status: str = Field(..., description="correct or wrong")
    predicted_category: str
    selected_category: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    explanation: str
    shap_top_tokens: Optional[List[Dict[str, Any]]] = None


class IdentityVerificationResult(BaseModel):
    """Identity verification result schema."""
    status: str = Field(..., description="pass, fail, or warning")
    checks: Dict[str, bool]
    explanation: str
    extracted_fields: Dict[str, Any]


class QRVerificationResult(BaseModel):
    """QR code verification result schema."""
    detected: bool
    valid: Optional[bool] = None
    status: str = Field(..., description="valid, invalid, or not_found")
    explanation: str
    bounding_box: Optional[List[List[float]]] = None
    qr_cert_number: Optional[str] = None


class LogoSignatureResult(BaseModel):
    """Logo and signature verification result schema."""
    status: str = Field(..., description="pass, warning, or fail")
    logo: Dict[str, Any]
    signature: Dict[str, Any]
    explanation: str


class ForgeryDetectionResult(BaseModel):
    """Forgery detection result schema."""
    status: str = Field(..., description="pass, warning, or fail")
    qr: QRVerificationResult
    logo_signature: LogoSignatureResult
    tamper: Optional[Dict[str, Any]] = None
    evidence_paths: Optional[Dict[str, str]] = None


class ExpiryCheckResult(BaseModel):
    """Expiry validation result schema."""
    status: str = Field(..., description="valid, expired, renewal_required, or invalid")
    rule_fired: str
    explanation: str
    issue_date: Optional[str] = None
    expiry_date: Optional[str] = None
    days_remaining: Optional[int] = None


class VerificationChecks(BaseModel):
    """All verification checks result schema."""
    category_verification: CategoryVerificationResult
    identity_verification: IdentityVerificationResult
    forgery_detection: ForgeryDetectionResult
    expiry_check: ExpiryCheckResult


class VerificationResponse(BaseModel):
    """Complete verification response schema."""
    certificate_id: str
    selected_category: str
    extracted_fields: Dict[str, Any]
    checks: VerificationChecks
    overall_status: str = Field(..., description="verified, rejected, or warning")
    risk_score: int = Field(..., ge=0, le=100)
    created_at: datetime


class CertificateHistoryItem(BaseModel):
    """Certificate history item schema."""
    certificate_id: str
    selected_category: str
    overall_status: str
    risk_score: int
    created_at: datetime


class HistoryResponse(BaseModel):
    """History response schema."""
    items: List[CertificateHistoryItem]
    total: int
