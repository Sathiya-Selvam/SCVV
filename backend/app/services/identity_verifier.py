"""
Identity Verification Service
Verifies name, certificate number, authority; detects duplicates and impersonation.

Why this module exists:
- Academic: Shows rule-based + ML hybrid approach
- Industry: Identity verification is critical for security
"""

from typing import Dict, Any, Optional, List
from difflib import SequenceMatcher
import hashlib
import logging
from datetime import datetime

from app.services.field_extractor import extract_fields
from app.db.mongo import MongoDB

logger = logging.getLogger(__name__)


class IdentityVerifier:
    """
    Identity verification service.
    
    Performs:
    1. Rule-based validation (format checks, whitelists)
    2. Similarity matching (fuzzy string matching)
    3. Duplicate detection (database queries)
    """
    
    def __init__(self):
        """Initialize identity verifier with rules and whitelists."""
        # Certificate number format patterns (regex)
        self.cert_number_formats = {
            "community": r"^[A-Z]{2,4}[-]?\d{4,10}$",
            "income": r"^[A-Z]{2,4}[-]?\d{4,10}$|^INC[-]?\d{4,10}$",
            "birth": r"^[A-Z]{2,4}[-]?\d{4,10}$|^REG[-]?\d{4,10}$",
            "license": r"^DL[-]?[A-Z0-9]{8,15}$|^[A-Z]{2}\d{2}\d{4}\d{7}$",
            "education": r"^[A-Z]{2,4}[-]?\d{4,10}$|^DEG[-]?\d{4,10}$",
        }
        
        # Authority whitelist (valid issuing authorities per category)
        self.authority_whitelist = {
            "community": [
                "District Collector",
                "District Collector Office",
                "Tahsildar",
                "Revenue Department",
                "Sub Divisional Magistrate",
            ],
            "income": [
                "District Collector",
                "Tahsildar",
                "Revenue Department",
                "Sub Divisional Magistrate",
            ],
            "birth": [
                "Registrar",
                "Municipality",
                "Corporation",
                "Birth Registration Office",
            ],
            "license": [
                "RTO",
                "Regional Transport Office",
                "Transport Department",
            ],
            "education": [
                "University",
                "College",
                "Board",
                "Education Department",
            ],
        }
        
        # Name validation rules
        self.name_min_length = 3
        self.name_max_length = 50
    
    def validate_certificate_number_format(self, cert_number: str, category: str) -> Dict[str, Any]:
        """
        Validate certificate number format using regex patterns.
        
        Args:
            cert_number: Certificate number to validate
            category: Certificate category
        
        Returns:
            Dictionary with validation result
        """
        import re
from typing import Dict, Any, Optional, List
        
        if not cert_number:
            return {
                "valid": False,
                "reason": "Certificate number is empty"
            }
        
        pattern = self.cert_number_formats.get(category.lower())
        if not pattern:
            # No pattern defined for category, accept any format
            return {
                "valid": True,
                "reason": "No format pattern defined for category"
            }
        
        match = re.match(pattern, cert_number.upper())
        if match:
            return {
                "valid": True,
                "reason": f"Format matches pattern for {category}"
            }
        else:
            return {
                "valid": False,
                "reason": f"Format does not match expected pattern for {category}"
            }
    
    def validate_authority(self, authority: str, category: str) -> Dict[str, Any]:
        """
        Validate issuing authority against whitelist.
        
        Args:
            authority: Authority name to validate
            category: Certificate category
        
        Returns:
            Dictionary with validation result and similarity scores
        """
        if not authority:
            return {
                "valid": False,
                "in_whitelist": False,
                "reason": "Authority is empty",
                "similarity_scores": {}
            }
        
        whitelist = self.authority_whitelist.get(category.lower(), [])
        
        if not whitelist:
            # No whitelist defined, accept any authority
            return {
                "valid": True,
                "in_whitelist": False,
                "reason": "No whitelist defined for category",
                "similarity_scores": {}
            }
        
        # Fuzzy match against whitelist
        authority_lower = authority.lower()
        similarity_scores = {}
        
        for valid_authority in whitelist:
            similarity = SequenceMatcher(None, authority_lower, valid_authority.lower()).ratio()
            similarity_scores[valid_authority] = similarity
        
        # Find best match
        best_match = max(similarity_scores.items(), key=lambda x: x[1]) if similarity_scores else (None, 0.0)
        best_authority, best_score = best_match
        
        # Threshold for acceptance (80% similarity)
        threshold = 0.8
        
        if best_score >= threshold:
            return {
                "valid": True,
                "in_whitelist": True,
                "matched_authority": best_authority,
                "similarity_score": best_score,
                "reason": f"Matches whitelist authority: {best_authority}",
                "similarity_scores": similarity_scores
            }
        else:
            return {
                "valid": False,
                "in_whitelist": False,
                "best_match": best_authority,
                "similarity_score": best_score,
                "reason": f"Authority not in whitelist. Best match: {best_authority} ({best_score:.2%})",
                "similarity_scores": similarity_scores
            }
    
    def validate_name(self, name: str) -> Dict[str, Any]:
        """
        Validate name format.
        
        Args:
            name: Name to validate
        
        Returns:
            Dictionary with validation result
        """
        if not name:
            return {
                "valid": False,
                "reason": "Name is empty"
            }
        
        # Check length
        if len(name) < self.name_min_length:
            return {
                "valid": False,
                "reason": f"Name too short (minimum {self.name_min_length} characters)"
            }
        
        if len(name) > self.name_max_length:
            return {
                "valid": False,
                "reason": f"Name too long (maximum {self.name_max_length} characters)"
            }
        
        # Check for invalid characters (only letters and spaces allowed)
        if not re.match(r"^[A-Z\s]+$", name.upper()):
            return {
                "valid": False,
                "reason": "Name contains invalid characters (only letters and spaces allowed)"
            }
        
        return {
            "valid": True,
            "reason": "Name format is valid"
        }
    
    async def check_duplicates(
        self,
        certificate_number: Optional[str],
        name: Optional[str],
        file_hash: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Check for duplicate certificates in database.
        
        Args:
            certificate_number: Certificate number to check
            name: Name to check
            file_hash: SHA256 hash of file (for exact duplicate detection)
        
        Returns:
            Dictionary with duplicate detection results
        """
        db = MongoDB.db()
        certificates_collection = db["certificates"]
        extracted_fields_collection = db["extracted_fields"]
        
        duplicates = {
            "certificate_number_duplicate": False,
            "name_number_duplicate": False,
            "file_hash_duplicate": False,
            "duplicate_certificate_ids": [],
            "warnings": []
        }
        
        try:
            # Check certificate number duplicate
            if certificate_number:
                cert_num_matches = await certificates_collection.find({
                    "extracted_fields.certificate_number": certificate_number.upper()
                }).to_list(length=10)
                
                if cert_num_matches:
                    duplicates["certificate_number_duplicate"] = True
                    duplicates["duplicate_certificate_ids"].extend([
                        cert["certificate_id"] for cert in cert_num_matches
                    ])
                    duplicates["warnings"].append(
                        f"Certificate number '{certificate_number}' already exists in database"
                    )
            
            # Check name + certificate number combination (impersonation risk)
            if certificate_number and name:
                name_num_matches = await certificates_collection.find({
                    "extracted_fields.certificate_number": certificate_number.upper(),
                    "extracted_fields.name": {"$ne": name.upper()}
                }).to_list(length=10)
                
                if name_num_matches:
                    duplicates["name_number_duplicate"] = True
                    duplicates["warnings"].append(
                        f"Certificate number '{certificate_number}' exists with different name (possible impersonation)"
                    )
            
            # Check file hash duplicate (exact file re-upload)
            if file_hash:
                hash_matches = await certificates_collection.find({
                    "file_hash_sha256": file_hash
                }).to_list(length=10)
                
                if hash_matches:
                    duplicates["file_hash_duplicate"] = True
                    duplicates["warnings"].append(
                        "Same file was uploaded before (exact duplicate)"
                    )
        
        except Exception as e:
            logger.error(f"Error checking duplicates: {e}")
            duplicates["error"] = str(e)
        
        return duplicates
    
    def calculate_name_similarity(self, name1: str, name2: str) -> float:
        """
        Calculate similarity between two names using fuzzy matching.
        
        Args:
            name1: First name
            name2: Second name
        
        Returns:
            Similarity score (0.0-1.0)
        """
        if not name1 or not name2:
            return 0.0
        
        return SequenceMatcher(None, name1.upper(), name2.upper()).ratio()
    
    async def verify_identity(
        self,
        ocr_text: str,
        category: str,
        file_hash: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Main function to verify identity.
        
        This is called by the verification pipeline.
        
        Args:
            ocr_text: Extracted OCR text
            category: Certificate category
            file_hash: SHA256 hash of uploaded file (for duplicate detection)
        
        Returns:
            Dictionary with verification results
        """
        # Extract fields
        fields = extract_fields(ocr_text, category)
        
        name = fields.get("name")
        cert_number = fields.get("certificate_number")
        authority = fields.get("issuing_authority")
        
        # Run validations
        cert_number_validation = self.validate_certificate_number_format(cert_number, category) if cert_number else {"valid": False, "reason": "Certificate number not found"}
        authority_validation = self.validate_authority(authority, category) if authority else {"valid": False, "reason": "Authority not found"}
        name_validation = self.validate_name(name) if name else {"valid": False, "reason": "Name not found"}
        
        # Check duplicates
        duplicate_check = await self.check_duplicates(cert_number, name, file_hash)
        
        # Determine overall status
        all_validations_passed = (
            cert_number_validation.get("valid", False) and
            authority_validation.get("valid", False) and
            name_validation.get("valid", False)
        )
        
        has_duplicates = (
            duplicate_check.get("certificate_number_duplicate", False) or
            duplicate_check.get("file_hash_duplicate", False)
        )
        
        has_impersonation_risk = duplicate_check.get("name_number_duplicate", False)
        
        # Status determination
        if has_duplicates:
            status = "fail"
        elif has_impersonation_risk:
            status = "warning"
        elif not all_validations_passed:
            status = "fail"
        else:
            status = "pass"
        
        # Generate explanation
        reasons = []
        if not cert_number_validation.get("valid"):
            reasons.append(f"Certificate number: {cert_number_validation.get('reason')}")
        if not authority_validation.get("valid"):
            reasons.append(f"Authority: {authority_validation.get('reason')}")
        if not name_validation.get("valid"):
            reasons.append(f"Name: {name_validation.get('reason')}")
        if duplicate_check.get("warnings"):
            reasons.extend(duplicate_check.get("warnings", []))
        
        explanation = "; ".join(reasons) if reasons else "All identity checks passed"
        
        return {
            "status": status,
            "checks": {
                "certificate_number_format_valid": cert_number_validation.get("valid", False),
                "issuing_authority_in_whitelist": authority_validation.get("in_whitelist", False),
                "name_format_valid": name_validation.get("valid", False),
                "duplicate_certificate_number": duplicate_check.get("certificate_number_duplicate", False),
                "duplicate_file_hash": duplicate_check.get("file_hash_duplicate", False),
                "impersonation_risk": has_impersonation_risk,
            },
            "extracted_fields": fields,
            "validation_details": {
                "certificate_number": cert_number_validation,
                "authority": authority_validation,
                "name": name_validation,
            },
            "duplicate_check": duplicate_check,
            "explanation": explanation
        }


# Global instance
_identity_verifier_instance: Optional[IdentityVerifier] = None


def get_identity_verifier() -> IdentityVerifier:
    """Get or create identity verifier instance (singleton)."""
    global _identity_verifier_instance
    
    if _identity_verifier_instance is None:
        _identity_verifier_instance = IdentityVerifier()
    
    return _identity_verifier_instance


async def verify_identity(ocr_text: str, category: str, file_hash: Optional[str] = None) -> Dict[str, Any]:
    """
    Convenience function to verify identity.
    
    Args:
        ocr_text: Extracted OCR text
        category: Certificate category
        file_hash: SHA256 hash of uploaded file
    
    Returns:
        Verification result dictionary
    """
    verifier = get_identity_verifier()
    return await verifier.verify_identity(ocr_text, category, file_hash)
