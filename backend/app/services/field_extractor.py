"""
Field Extraction Service
Extracts structured fields (name, certificate number, authority, dates) from OCR text.

Why this module exists:
- Academic: Shows NLP/pattern matching skills
- Industry: Field extraction is essential for document verification
"""

import re
from typing import Dict, Any, Optional, List
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class FieldExtractor:
    """
    Extract structured fields from certificate OCR text.
    
    Academic Note:
    - Uses regex patterns and heuristics
    - Can be upgraded to NER (Named Entity Recognition) for better accuracy
    - Handles multiple date formats (common in Indian certificates)
    """
    
    def __init__(self):
        """Initialize field extractor with regex patterns."""
        # Certificate number patterns (category-specific)
        self.cert_number_patterns = {
            "community": [
                r"CERT[-\s]?(\d{4,10})",
                r"CERTIFICATE[-\s]?NUMBER[:\s]+([A-Z0-9\-]+)",
                r"CERT[-\s]?([A-Z]{2,4}[-]?\d{4,10})",
            ],
            "income": [
                r"INCOME[-\s]?CERT[-\s]?(\d{4,10})",
                r"CERTIFICATE[-\s]?NUMBER[:\s]+([A-Z0-9\-]+)",
                r"INC[-\s]?(\d{4,10})",
            ],
            "birth": [
                r"REGISTRATION[-\s]?NUMBER[:\s]+([A-Z0-9\-]+)",
                r"REG[-\s]?(\d{4,10})",
                r"BIRTH[-\s]?CERT[-\s]?(\d{4,10})",
            ],
            "license": [
                r"LICENSE[-\s]?NUMBER[:\s]+([A-Z0-9\-]+)",
                r"DL[-\s]?([A-Z0-9\-]+)",
                r"LIC[-\s]?(\d{4,10})",
            ],
            "education": [
                r"DEGREE[-\s]?NUMBER[:\s]+([A-Z0-9\-]+)",
                r"DEG[-\s]?(\d{4,10})",
                r"CERTIFICATE[-\s]?NUMBER[:\s]+([A-Z0-9\-]+)",
            ],
        }
        
        # Name patterns
        self.name_patterns = [
            r"(?:This is to certify that|Name[:\s]+|Name of|Applicant[:\s]+)([A-Z][A-Z\s]{2,50}?)(?:\s+son|daughter|was born|has|is|Certificate)",
            r"Name[:\s]+([A-Z][A-Z\s]{2,50})",
            r"([A-Z][A-Z\s]{2,50})\s+(?:son|daughter|was born)",
        ]
        
        # Authority patterns
        self.authority_patterns = [
            r"(?:Issued by|Issuing Authority|Authority|Signature of|Registrar|Collector)[:\s]+([A-Z][A-Z\s,]{5,100})",
            r"([A-Z][A-Z\s]+(?:Office|Authority|Department|Collector|Registrar|RTO))",
        ]
        
        # Date patterns (multiple formats)
        self.date_patterns = [
            r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",  # DD/MM/YYYY or DD-MM-YYYY
            r"(\d{2,4}[/-]\d{1,2}[/-]\d{1,2})",  # YYYY/MM/DD
            r"(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{2,4})",  # DD Mon YYYY
        ]
    
    def extract_name(self, ocr_text: str) -> Optional[str]:
        """
        Extract person's name from OCR text.
        
        Args:
            ocr_text: Full OCR text
        
        Returns:
            Extracted name or None
        """
        if not ocr_text:
            return None
        
        # Try each pattern
        for pattern in self.name_patterns:
            match = re.search(pattern, ocr_text, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                # Clean up name
                name = re.sub(r'\s+', ' ', name)  # Multiple spaces to single
                name = name.upper()  # Normalize to uppercase
                # Remove common prefixes/suffixes
                name = re.sub(r'^(MR|MRS|MS|SRI|SMT|SHRI)\s+', '', name, flags=re.IGNORECASE)
                if len(name) > 3:  # Valid name length
                    return name
        
        return None
    
    def extract_certificate_number(self, ocr_text: str, category: str) -> Optional[str]:
        """
        Extract certificate number from OCR text.
        
        Args:
            ocr_text: Full OCR text
            category: Certificate category (for pattern selection)
        
        Returns:
            Extracted certificate number or None
        """
        if not ocr_text:
            return None
        
        # Get patterns for category
        patterns = self.cert_number_patterns.get(category.lower(), [])
        
        # Also try generic patterns
        patterns.extend([
            r"CERTIFICATE[-\s]?NUMBER[:\s]+([A-Z0-9\-]+)",
            r"CERT[-\s]?NUMBER[:\s]+([A-Z0-9\-]+)",
            r"NUMBER[:\s]+([A-Z0-9\-]{4,20})",
        ])
        
        for pattern in patterns:
            match = re.search(pattern, ocr_text, re.IGNORECASE)
            if match:
                cert_num = match.group(1).strip()
                if len(cert_num) >= 4:  # Valid certificate number length
                    return cert_num.upper()
        
        return None
    
    def extract_authority(self, ocr_text: str) -> Optional[str]:
        """
        Extract issuing authority from OCR text.
        
        Args:
            ocr_text: Full OCR text
        
        Returns:
            Extracted authority name or None
        """
        if not ocr_text:
            return None
        
        for pattern in self.authority_patterns:
            match = re.search(pattern, ocr_text, re.IGNORECASE)
            if match:
                authority = match.group(1).strip()
                # Clean up
                authority = re.sub(r'\s+', ' ', authority)
                authority = authority.title()  # Title case
                if len(authority) > 5:  # Valid authority length
                    return authority
        
        return None
    
    def extract_dates(self, ocr_text: str) -> Dict[str, Optional[str]]:
        """
        Extract issue date and expiry date from OCR text.
        
        Args:
            ocr_text: Full OCR text
        
        Returns:
            Dictionary with 'issue_date' and 'expiry_date' (ISO format YYYY-MM-DD)
        """
        if not ocr_text:
            return {"issue_date": None, "expiry_date": None}
        
        dates_found = []
        
        # Find all date patterns
        for pattern in self.date_patterns:
            matches = re.findall(pattern, ocr_text)
            dates_found.extend(matches)
        
        # Parse dates
        parsed_dates = []
        for date_str in dates_found:
            try:
                # Try different formats
                for fmt in ["%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d", "%Y-%m-%d", "%d %B %Y", "%d %b %Y"]:
                    try:
                        parsed = datetime.strptime(date_str, fmt)
                        parsed_dates.append(parsed)
                        break
                    except ValueError:
                        continue
            except Exception:
                continue
        
        # Sort dates (earliest first)
        parsed_dates.sort()
        
        issue_date = None
        expiry_date = None
        
        if len(parsed_dates) >= 1:
            issue_date = parsed_dates[0].strftime("%Y-%m-%d")
        
        if len(parsed_dates) >= 2:
            expiry_date = parsed_dates[-1].strftime("%Y-%m-%d")
        elif "expiry" in ocr_text.lower() or "valid until" in ocr_text.lower():
            # If expiry mentioned but only one date found, assume it's expiry
            if len(parsed_dates) == 1:
                expiry_date = parsed_dates[0].strftime("%Y-%m-%d")
                issue_date = None
        
        return {
            "issue_date": issue_date,
            "expiry_date": expiry_date
        }
    
    def extract_all_fields(self, ocr_text: str, category: str) -> Dict[str, Any]:
        """
        Extract all fields from OCR text.
        
        This is the main function used by the verification pipeline.
        
        Args:
            ocr_text: Full OCR text
            category: Certificate category
        
        Returns:
            Dictionary with all extracted fields
        """
        name = self.extract_name(ocr_text)
        cert_number = self.extract_certificate_number(ocr_text, category)
        authority = self.extract_authority(ocr_text)
        dates = self.extract_dates(ocr_text)
        
        return {
            "name": name,
            "certificate_number": cert_number,
            "issuing_authority": authority,
            "issue_date": dates["issue_date"],
            "expiry_date": dates["expiry_date"],
            "extraction_confidence": self._calculate_confidence(name, cert_number, authority)
        }
    
    def _calculate_confidence(self, name: Optional[str], cert_number: Optional[str], authority: Optional[str]) -> float:
        """
        Calculate extraction confidence based on how many fields were found.
        
        Args:
            name: Extracted name
            cert_number: Extracted certificate number
            authority: Extracted authority
        
        Returns:
            Confidence score (0.0-1.0)
        """
        fields_found = sum([
            1 if name else 0,
            1 if cert_number else 0,
            1 if authority else 0
        ])
        
        # 3 fields = 1.0, 2 fields = 0.7, 1 field = 0.4, 0 fields = 0.0
        confidence_map = {3: 1.0, 2: 0.7, 1: 0.4, 0: 0.0}
        return confidence_map.get(fields_found, 0.0)


# Global instance
_field_extractor_instance: Optional[FieldExtractor] = None


def get_field_extractor() -> FieldExtractor:
    """Get or create field extractor instance (singleton)."""
    global _field_extractor_instance
    
    if _field_extractor_instance is None:
        _field_extractor_instance = FieldExtractor()
    
    return _field_extractor_instance


def extract_fields(ocr_text: str, category: str) -> Dict[str, Any]:
    """
    Convenience function to extract all fields.
    
    Args:
        ocr_text: Full OCR text
        category: Certificate category
    
    Returns:
        Dictionary with extracted fields
    """
    extractor = get_field_extractor()
    return extractor.extract_all_fields(ocr_text, category)
