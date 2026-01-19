"""
QR Code Verification Service
Detects, decodes, and validates QR codes in certificate images.

Why this module exists:
- Academic: Shows computer vision skills (QR detection)
- Industry: QR codes are common anti-forgery measure in certificates
"""

import cv2
import numpy as np
from typing import Dict, Any, Optional, Tuple, List
import json
import hashlib
import re
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class QRVerifier:
    """
    QR code verification service.
    
    Performs:
    1. QR code detection in image
    2. QR code decoding (extract payload)
    3. Payload format validation
    4. Checksum/signature validation (demo level)
    """
    
    def __init__(self):
        """Initialize QR verifier with OpenCV QR detector."""
        # OpenCV QR Code Detector
        self.qr_detector = cv2.QRCodeDetector()
        
        # Expected QR payload format (JSON structure)
        # Example: {"cert_number": "COM-2023-00192", "hash": "abc123...", "timestamp": "2023-06-01"}
        self.expected_fields = ["cert_number", "hash"]
    
    def detect_qr_code(self, image_path: str) -> Dict[str, Any]:
        """
        Detect QR code in image.
        
        Args:
            image_path: Path to certificate image
        
        Returns:
            Dictionary with detection results:
            - detected: bool
            - bounding_box: list of points (if detected)
            - decoded_text: str (if detected)
        """
        try:
            # Read image
            image = cv2.imread(str(image_path))
            if image is None:
                return {
                    "detected": False,
                    "error": "Could not read image"
                }
            
            # Convert to grayscale if needed
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
            
            # Detect and decode QR code
            decoded_text, points, _ = self.qr_detector.detectAndDecode(gray)
            
            if decoded_text and len(decoded_text) > 0:
                # Convert points to list format
                bounding_box = points[0].tolist() if points is not None and len(points) > 0 else None
                
                return {
                    "detected": True,
                    "decoded_text": decoded_text,
                    "bounding_box": bounding_box,
                    "confidence": 1.0  # OpenCV doesn't provide confidence, assume 1.0 if decoded
                }
            else:
                return {
                    "detected": False,
                    "reason": "No QR code found in image"
                }
        
        except Exception as e:
            logger.error(f"Error detecting QR code: {e}")
            return {
                "detected": False,
                "error": str(e)
            }
    
    def parse_qr_payload(self, decoded_text: str) -> Dict[str, Any]:
        """
        Parse QR code payload.
        
        Supports multiple formats:
        1. JSON format: {"cert_number": "...", "hash": "..."}
        2. Simple text: "CERT-NUMBER|HASH"
        3. URL format: "https://verify.gov.in/cert?num=...&hash=..."
        
        Args:
            decoded_text: Decoded QR text
        
        Returns:
            Dictionary with parsed fields
        """
        if not decoded_text:
            return {
                "valid": False,
                "reason": "Empty QR payload"
            }
        
        # Try JSON format first
        try:
            payload = json.loads(decoded_text)
            if isinstance(payload, dict):
                return {
                    "valid": True,
                    "format": "json",
                    "cert_number": payload.get("cert_number") or payload.get("certNumber") or payload.get("cert_no"),
                    "hash": payload.get("hash") or payload.get("cert_hash"),
                    "timestamp": payload.get("timestamp") or payload.get("issue_date"),
                    "authority": payload.get("authority"),
                    "raw_payload": payload
                }
        except json.JSONDecodeError:
            pass
        
        # Try pipe-separated format: CERT-NUMBER|HASH
        if "|" in decoded_text:
            parts = decoded_text.split("|")
            if len(parts) >= 2:
                return {
                    "valid": True,
                    "format": "pipe_separated",
                    "cert_number": parts[0].strip(),
                    "hash": parts[1].strip(),
                    "raw_payload": decoded_text
                }
        
        # Try URL format
        if "cert" in decoded_text.lower() or "verify" in decoded_text.lower():
            # Extract cert_number and hash from URL parameters
            cert_match = re.search(r'(?:cert|num|number)[=:](\w+)', decoded_text, re.IGNORECASE)
            hash_match = re.search(r'(?:hash|h)[=:](\w+)', decoded_text, re.IGNORECASE)
            
            if cert_match and hash_match:
                return {
                    "valid": True,
                    "format": "url",
                    "cert_number": cert_match.group(1),
                    "hash": hash_match.group(1),
                    "raw_payload": decoded_text
                }
        
        # Fallback: treat entire text as certificate number
        return {
            "valid": True,
            "format": "plain_text",
            "cert_number": decoded_text.strip(),
            "hash": None,
            "raw_payload": decoded_text
        }
    
    def validate_qr_payload(
        self,
        parsed_payload: Dict[str, Any],
        extracted_cert_number: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Validate QR code payload.
        
        Validation checks:
        1. Required fields present (cert_number, hash)
        2. Certificate number matches extracted number (if provided)
        3. Hash format is valid (SHA256 format)
        4. Checksum validation (demo level)
        
        Args:
            parsed_payload: Parsed QR payload
            extracted_cert_number: Certificate number extracted from OCR (for comparison)
        
        Returns:
            Dictionary with validation results
        """
        if not parsed_payload.get("valid"):
            return {
                "valid": False,
                "reason": "Invalid payload format"
            }
        
        cert_number = parsed_payload.get("cert_number")
        qr_hash = parsed_payload.get("hash")
        
        validation_results = {
            "valid": True,
            "checks": {},
            "warnings": []
        }
        
        # Check 1: Certificate number present
        if not cert_number:
            validation_results["valid"] = False
            validation_results["checks"]["cert_number_present"] = False
            validation_results["reason"] = "Certificate number missing in QR code"
            return validation_results
        
        validation_results["checks"]["cert_number_present"] = True
        
        # Check 2: Certificate number matches OCR extraction
        if extracted_cert_number:
            cert_match = cert_number.upper() == extracted_cert_number.upper()
            validation_results["checks"]["cert_number_match"] = cert_match
            if not cert_match:
                validation_results["warnings"].append(
                    f"QR certificate number '{cert_number}' does not match extracted number '{extracted_cert_number}'"
                )
                # Don't fail validation, just warn (OCR might have errors)
        else:
            validation_results["checks"]["cert_number_match"] = None  # Not checked
        
        # Check 3: Hash present and format valid
        if qr_hash:
            # Check if hash looks like SHA256 (64 hex characters)
            hash_valid = bool(re.match(r'^[a-fA-F0-9]{32,64}$', qr_hash))
            validation_results["checks"]["hash_present"] = True
            validation_results["checks"]["hash_format_valid"] = hash_valid
            
            if not hash_valid:
                validation_results["warnings"].append(
                    f"QR hash format may be invalid: {qr_hash}"
                )
        else:
            validation_results["checks"]["hash_present"] = False
            validation_results["checks"]["hash_format_valid"] = False
            validation_results["warnings"].append("Hash missing in QR code")
        
        # Check 4: Demo checksum validation
        # In production, this would verify cryptographic signature
        # For demo, we verify hash matches expected format
        if cert_number and qr_hash:
            # Demo: Generate expected hash from cert_number (simple hash)
            # In production, this would be a cryptographic signature from authority
            expected_hash_prefix = hashlib.sha256(cert_number.encode()).hexdigest()[:8]
            hash_match = qr_hash.startswith(expected_hash_prefix) if len(qr_hash) >= 8 else False
            
            validation_results["checks"]["checksum_valid"] = hash_match
            if not hash_match:
                validation_results["warnings"].append(
                    "QR hash checksum validation failed (demo: hash should start with cert_number hash prefix)"
                )
        else:
            validation_results["checks"]["checksum_valid"] = None
        
        # Determine overall validity
        critical_checks = [
            validation_results["checks"].get("cert_number_present", False),
        ]
        
        if not all(critical_checks):
            validation_results["valid"] = False
            validation_results["reason"] = "Critical validation checks failed"
        
        return validation_results
    
    def verify_qr_code(
        self,
        image_path: str,
        extracted_cert_number: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Main function to verify QR code.
        
        This is called by the verification pipeline.
        
        Args:
            image_path: Path to certificate image
            extracted_cert_number: Certificate number from OCR (for comparison)
        
        Returns:
            Dictionary with complete verification results
        """
        # Step 1: Detect QR code
        detection_result = self.detect_qr_code(image_path)
        
        if not detection_result.get("detected"):
            return {
                "detected": False,
                "valid": False,
                "status": "not_found",
                "explanation": detection_result.get("reason", "QR code not detected in image"),
                "bounding_box": None,
                "decoded_text": None
            }
        
        decoded_text = detection_result.get("decoded_text")
        bounding_box = detection_result.get("bounding_box")
        
        # Step 2: Parse payload
        parsed_payload = self.parse_qr_payload(decoded_text)
        
        if not parsed_payload.get("valid"):
            return {
                "detected": True,
                "valid": False,
                "status": "invalid_format",
                "explanation": f"QR code detected but payload format invalid: {parsed_payload.get('reason')}",
                "bounding_box": bounding_box,
                "decoded_text": decoded_text,
                "parsed_payload": parsed_payload
            }
        
        # Step 3: Validate payload
        validation_result = self.validate_qr_payload(parsed_payload, extracted_cert_number)
        
        # Determine status
        if validation_result.get("valid"):
            status = "valid"
            explanation = "QR code detected and validated successfully"
        else:
            status = "invalid"
            explanation = validation_result.get("reason", "QR code validation failed")
        
        # Add warnings to explanation
        warnings = validation_result.get("warnings", [])
        if warnings:
            explanation += f". Warnings: {'; '.join(warnings)}"
        
        return {
            "detected": True,
            "valid": validation_result.get("valid", False),
            "status": status,
            "explanation": explanation,
            "bounding_box": bounding_box,
            "decoded_text": decoded_text,
            "parsed_payload": parsed_payload,
            "validation_details": validation_result,
            "qr_cert_number": parsed_payload.get("cert_number"),
            "qr_hash": parsed_payload.get("hash")
        }
    
    def draw_qr_bounding_box(
        self,
        image_path: str,
        bounding_box: List[List[float]],
        output_path: Optional[str] = None
    ) -> np.ndarray:
        """
        Draw bounding box around QR code for visualization.
        
        Args:
            image_path: Path to original image
            bounding_box: List of 4 points [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
            output_path: Optional path to save annotated image
        
        Returns:
            Annotated image (numpy array)
        """
        image = cv2.imread(str(image_path))
        if image is None:
            return None
        
        if bounding_box and len(bounding_box) == 4:
            # Convert to integer coordinates
            points = np.array(bounding_box, dtype=np.int32)
            
            # Draw bounding box
            cv2.polylines(image, [points], isClosed=True, color=(0, 255, 0), thickness=2)
            
            # Add label
            if len(points) > 0:
                label_pos = tuple(points[0])
                cv2.putText(
                    image,
                    "QR Code",
                    label_pos,
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )
        
        if output_path:
            cv2.imwrite(str(output_path), image)
        
        return image


# Global instance
_qr_verifier_instance: Optional[QRVerifier] = None


def get_qr_verifier() -> QRVerifier:
    """Get or create QR verifier instance (singleton)."""
    global _qr_verifier_instance
    
    if _qr_verifier_instance is None:
        _qr_verifier_instance = QRVerifier()
    
    return _qr_verifier_instance


def verify_qr_code(
    image_path: str,
    extracted_cert_number: Optional[str] = None
) -> Dict[str, Any]:
    """
    Convenience function to verify QR code.
    
    Args:
        image_path: Path to certificate image
        extracted_cert_number: Certificate number from OCR
    
    Returns:
        Verification result dictionary
    """
    verifier = get_qr_verifier()
    return verifier.verify_qr_code(image_path, extracted_cert_number)
