"""
Verification Pipeline Orchestrator
Runs all verification modules in order and aggregates results.

Why this module exists:
- Academic: Shows system integration and orchestration
- Industry: Centralizes pipeline logic, makes it testable and maintainable
"""

import uuid
import hashlib
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path
import logging
import cv2
import numpy as np
from datetime import datetime

from app.services.ocr_service import process_certificate_image
from app.services.field_extractor import extract_fields
from app.services.category_classifier import verify_category
from app.services.identity_verifier import verify_identity
from app.services.qr_verifier import verify_qr_code
from app.services.logo_signature_verifier import verify_logo_and_signature
from app.services.expiry_validator import validate_from_extracted_fields
from app.db.mongo import MongoDB

logger = logging.getLogger(__name__)


class VerificationOrchestrator:
    """
    Orchestrates the complete verification pipeline.
    
    Runs modules in order:
    1. OCR extraction
    2. Field extraction
    3. Category verification
    4. Identity verification
    5. Forgery detection (QR, logo, signature)
    6. Expiry validation
    7. Risk score calculation
    8. MongoDB storage
    """
    
    def __init__(self):
        """Initialize orchestrator."""
        self.evidence_dir = Path("backend/evidence")
        self.evidence_dir.mkdir(exist_ok=True, parents=True)
    
    def calculate_file_hash(self, file_path: str) -> str:
        """
        Calculate SHA256 hash of file for duplicate detection.
        
        Args:
            file_path: Path to file
        
        Returns:
            SHA256 hash string
        """
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def calculate_risk_score(self, checks: Dict[str, Any]) -> int:
        """
        Calculate risk score (0-100) based on verification results.
        
        Risk scoring (from architecture):
        - Category mismatch: +40
        - Identity fail: +30
        - Duplicate/impersonation: +25
        - Tampering detected: +35
        - QR invalid: +25
        - Logo missing/low: +15
        - Signature missing/low: +15
        - Expired: +40
        - Renewal required: +20
        
        Args:
            checks: Dictionary with all verification check results
        
        Returns:
            Risk score (0-100)
        """
        risk_score = 0
        
        # Category verification
        category_status = checks.get("category_verification", {}).get("status", "correct")
        if category_status == "wrong":
            risk_score += 40
        
        # Identity verification
        identity_status = checks.get("identity_verification", {}).get("status", "pass")
        if identity_status == "fail":
            risk_score += 30
        elif identity_status == "warning":
            risk_score += 15
        
        # Duplicate/impersonation
        identity_checks = checks.get("identity_verification", {}).get("checks", {})
        if identity_checks.get("duplicate_certificate_number") or identity_checks.get("impersonation_risk"):
            risk_score += 25
        
        # Forgery detection
        forgery_status = checks.get("forgery_detection", {}).get("status", "pass")
        if forgery_status == "fail":
            risk_score += 35
        elif forgery_status == "warning":
            risk_score += 15
        
        # QR code
        qr_result = checks.get("forgery_detection", {}).get("qr", {})
        if qr_result.get("detected") and not qr_result.get("valid"):
            risk_score += 25
        elif not qr_result.get("detected"):
            risk_score += 10  # Missing QR is less severe
        
        # Logo
        logo_result = checks.get("forgery_detection", {}).get("logo_signature", {}).get("logo", {})
        if not logo_result.get("detected"):
            risk_score += 15
        elif logo_result.get("confidence", 0) < 0.6:
            risk_score += 10
        
        # Signature
        signature_result = checks.get("forgery_detection", {}).get("logo_signature", {}).get("signature", {})
        if not signature_result.get("detected"):
            risk_score += 15
        elif signature_result.get("verified") is False:
            risk_score += 10
        
        # Expiry
        expiry_status = checks.get("expiry_check", {}).get("status", "valid")
        if expiry_status == "expired":
            risk_score += 40
        elif expiry_status == "renewal_required":
            risk_score += 20
        elif expiry_status == "invalid":
            risk_score += 15
        
        return min(risk_score, 100)  # Cap at 100
    
    def determine_overall_status(self, checks: Dict[str, Any], risk_score: int) -> str:
        """
        Determine overall status based on checks and risk score.
        
        Logic (from architecture):
        - verified: risk_score < 25 AND no hard fail flags
        - warning: 25 <= risk_score < 60 OR only soft failures
        - rejected: risk_score >= 60 OR any hard fail
        
        Args:
            checks: Dictionary with all verification check results
            risk_score: Calculated risk score
        
        Returns:
            Overall status: "verified", "rejected", or "warning"
        """
        # Hard fail flags
        category_status = checks.get("category_verification", {}).get("status", "correct")
        expiry_status = checks.get("expiry_check", {}).get("status", "valid")
        tamper_detected = checks.get("forgery_detection", {}).get("tamper", {}).get("tampered", False)
        
        hard_fails = [
            category_status == "wrong",
            expiry_status == "expired",
            tamper_detected
        ]
        
        if any(hard_fails) or risk_score >= 60:
            return "rejected"
        elif risk_score < 25 and not any(hard_fails):
            return "verified"
        else:
            return "warning"
    
    async def run_verification_pipeline(
        self,
        file_path: str,
        selected_category: str,
        certificate_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Run complete verification pipeline.
        
        This is the main function called by the API endpoint.
        
        Args:
            file_path: Path to uploaded certificate file
            selected_category: User-selected category
            certificate_id: Optional certificate ID (if not provided, generates new UUID)
        
        Returns:
            Complete verification result dictionary
        """
        if certificate_id is None:
            certificate_id = str(uuid.uuid4())
        
        # Calculate file hash
        file_hash = self.calculate_file_hash(file_path)
        
        try:
            # Step 1: OCR extraction
            logger.info(f"Starting verification for certificate {certificate_id}")
            ocr_result = process_certificate_image(file_path)
            ocr_text = ocr_result.get("cleaned_text", "")
            
            if not ocr_text:
                raise ValueError("OCR extraction failed: No text extracted")
            
            # Step 2: Field extraction
            extracted_fields = extract_fields(ocr_text, selected_category)
            
            # Step 3: Category verification
            category_result = verify_category(ocr_text, selected_category)
            
            # Step 4: Identity verification
            identity_result = await verify_identity(ocr_text, selected_category, file_hash)
            
            # Step 5: QR code verification
            qr_result = verify_qr_code(file_path, extracted_fields.get("certificate_number"))
            
            # Step 6: Logo and signature verification
            logo_signature_result = verify_logo_and_signature(
                file_path,
                selected_category,
                extracted_fields.get("issuing_authority")
            )
            
            # Step 7: Expiry validation
            expiry_result = validate_from_extracted_fields(extracted_fields, selected_category)
            
            # Step 8: Create evidence images (if needed)
            evidence_paths = {}
            if qr_result.get("bounding_box") or logo_signature_result.get("logo", {}).get("bounding_box"):
                evidence_paths = await self._create_evidence_images(
                    certificate_id,
                    file_path,
                    qr_result,
                    logo_signature_result
                )
            
            # Step 9: Aggregate checks
            checks = {
                "category_verification": category_result,
                "identity_verification": identity_result,
                "forgery_detection": {
                    "status": logo_signature_result.get("status", "warning"),
                    "qr": {
                        "detected": qr_result.get("detected", False),
                        "valid": qr_result.get("valid"),
                        "status": qr_result.get("status", "not_found"),
                        "explanation": qr_result.get("explanation", ""),
                        "bounding_box": qr_result.get("bounding_box")
                    },
                    "logo_signature": logo_signature_result,
                    "tamper": {"tampered": False, "score": 0.0},  # Placeholder (Step 4h would implement)
                    "evidence_paths": evidence_paths
                },
                "expiry_check": expiry_result
            }
            
            # Step 10: Calculate risk score
            risk_score = self.calculate_risk_score(checks)
            
            # Step 11: Determine overall status
            overall_status = self.determine_overall_status(checks, risk_score)
            
            # Step 12: Prepare response
            result = {
                "certificate_id": certificate_id,
                "selected_category": selected_category,
                "extracted_fields": extracted_fields,
                "checks": checks,
                "overall_status": overall_status,
                "risk_score": risk_score,
                "created_at": datetime.now().isoformat()
            }
            
            # Step 13: Store in MongoDB
            await self._store_verification_result(result, file_path, file_hash)
            
            logger.info(f"Verification complete for {certificate_id}: {overall_status} (risk: {risk_score})")
            
            return result
        
        except Exception as e:
            logger.error(f"Error in verification pipeline: {e}")
            raise
    
    async def _create_evidence_images(
        self,
        certificate_id: str,
        file_path: str,
        qr_result: Dict[str, Any],
        logo_signature_result: Dict[str, Any]
    ) -> Dict[str, str]:
        """
        Create evidence images with bounding boxes.
        
        Args:
            certificate_id: Certificate ID
            file_path: Path to original image
            qr_result: QR verification result
            logo_signature_result: Logo/signature verification result
        
        Returns:
            Dictionary with evidence file paths
        """
        try:
            from app.services.qr_verifier import get_qr_verifier
            from app.services.logo_signature_verifier import get_logo_signature_verifier
            
            evidence_dir = self.evidence_dir / certificate_id
            evidence_dir.mkdir(exist_ok=True, parents=True)
            
            # Create overlay image
            image = cv2.imread(file_path)
            if image is None:
                return {}
            
            # Draw QR bounding box
            if qr_result.get("bounding_box"):
                qr_bbox = qr_result["bounding_box"]
                if len(qr_bbox) == 4:
                    points = np.array(qr_bbox, dtype=np.int32)
                    cv2.polylines(image, [points], isClosed=True, color=(0, 255, 0), thickness=2)
                    cv2.putText(image, "QR Code", tuple(points[0]), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Draw logo bounding box
            logo_bbox = logo_signature_result.get("logo", {}).get("bounding_box")
            if logo_bbox and len(logo_bbox) == 4:
                cv2.rectangle(image, (logo_bbox[0], logo_bbox[1]), (logo_bbox[2], logo_bbox[3]), (255, 0, 0), 2)
                cv2.putText(image, "Logo", (logo_bbox[0], logo_bbox[1] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
            
            # Draw signature bounding box
            signature_bbox = logo_signature_result.get("signature", {}).get("bounding_box")
            if signature_bbox and len(signature_bbox) == 4:
                cv2.rectangle(image, (signature_bbox[0], signature_bbox[1]), (signature_bbox[2], signature_bbox[3]), (0, 0, 255), 2)
                cv2.putText(image, "Signature", (signature_bbox[0], signature_bbox[1] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            # Save overlay image
            overlay_path = evidence_dir / "overlay.png"
            cv2.imwrite(str(overlay_path), image)
            
            return {
                "overlay_image": f"/api/v1/certificates/{certificate_id}/evidence/overlay.png"
            }
        
        except Exception as e:
            logger.error(f"Error creating evidence images: {e}")
            return {}
    
    async def _store_verification_result(
        self,
        result: Dict[str, Any],
        file_path: str,
        file_hash: str
    ):
        """
        Store verification result in MongoDB.
        
        Args:
            result: Complete verification result
            file_path: Path to uploaded file
            file_hash: SHA256 hash of file
        """
        try:
            db = MongoDB.db()
            certificates_collection = db["certificates"]
            extracted_fields_collection = db["extracted_fields"]
            verification_results_collection = db["verification_results"]
            
            certificate_id = result["certificate_id"]
            
            # Store certificate metadata
            certificate_doc = {
                "certificate_id": certificate_id,
                "original_filename": Path(file_path).name,
                "file_type": Path(file_path).suffix[1:].lower(),
                "file_path": str(file_path),
                "file_hash_sha256": file_hash,
                "selected_category": result["selected_category"],
                "created_at": datetime.now()
            }
            await certificates_collection.insert_one(certificate_doc)
            
            # Store extracted fields
            extracted_fields_doc = {
                "certificate_id": certificate_id,
                "ocr_text": ocr_text,  # Store OCR text
                **result["extracted_fields"],
                "extraction_confidence": result["extracted_fields"].get("extraction_confidence", 0.0),
                "created_at": datetime.now()
            }
            await extracted_fields_collection.insert_one(extracted_fields_doc)
            
            # Store verification results
            verification_doc = {
                "certificate_id": certificate_id,
                "category_verification": result["checks"]["category_verification"],
                "identity_verification": result["checks"]["identity_verification"],
                "forgery_detection": result["checks"]["forgery_detection"],
                "expiry_check": result["checks"]["expiry_check"],
                "overall_status": result["overall_status"],
                "risk_score": result["risk_score"],
                "created_at": datetime.now()
            }
            await verification_results_collection.insert_one(verification_doc)
            
            logger.info(f"Stored verification result for {certificate_id} in MongoDB")
        
        except Exception as e:
            logger.error(f"Error storing verification result: {e}")
            # Don't fail the request if storage fails, just log error


# Global instance
_orchestrator_instance: Optional[VerificationOrchestrator] = None


def get_orchestrator() -> VerificationOrchestrator:
    """Get or create orchestrator instance (singleton)."""
    global _orchestrator_instance
    
    if _orchestrator_instance is None:
        _orchestrator_instance = VerificationOrchestrator()
    
    return _orchestrator_instance
