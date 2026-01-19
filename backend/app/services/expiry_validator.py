"""
Expiry & Validity Validation Service
Validates certificate expiry dates and applies category-specific validity rules.

Why this module exists:
- Academic: Shows business logic and rule engine implementation
- Industry: Expiry validation is critical for certificate verification
"""

from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import logging

from app.services.field_extractor import extract_fields

logger = logging.getLogger(__name__)


class ExpiryValidator:
    """
    Expiry and validity validation service.
    
    Performs:
    1. Date validation (format, logical checks)
    2. Category-specific validity rules
    3. Status determination (valid/expired/renewal_required/invalid)
    """
    
    def __init__(self):
        """Initialize expiry validator with category-specific rules."""
        # Category-specific validity rules
        # Format: {category: {"validity_years": years, "has_expiry": bool, "renewal_days_before": days}}
        self.validity_rules = {
            "community": {
                "has_expiry": False,
                "validity_years": None,
                "renewal_days_before": None,
                "description": "Community certificates do not expire"
            },
            "income": {
                "has_expiry": True,
                "validity_years": 1,  # 1 year validity
                "renewal_days_before": 30,  # Renewal required 30 days before expiry
                "description": "Income certificates are valid for 1 year"
            },
            "birth": {
                "has_expiry": False,
                "validity_years": None,
                "renewal_days_before": None,
                "description": "Birth certificates do not expire"
            },
            "license": {
                "has_expiry": True,
                "validity_years": 5,  # 5 years validity
                "renewal_days_before": 60,  # Renewal required 60 days before expiry
                "description": "Driving licenses are valid for 5 years"
            },
            "education": {
                "has_expiry": False,
                "validity_years": None,
                "renewal_days_before": None,
                "description": "Education certificates do not expire"
            }
        }
    
    def validate_date_format(self, date_str: Optional[str]) -> Dict[str, Any]:
        """
        Validate date format and parse to datetime.
        
        Args:
            date_str: Date string in various formats
        
        Returns:
            Dictionary with validation result and parsed date
        """
        if not date_str:
            return {
                "valid": False,
                "parsed_date": None,
                "reason": "Date is empty"
            }
        
        # Try multiple date formats
        date_formats = [
            "%Y-%m-%d",  # ISO format
            "%d/%m/%Y",  # DD/MM/YYYY
            "%d-%m-%Y",  # DD-MM-YYYY
            "%m/%d/%Y",  # MM/DD/YYYY
            "%Y/%m/%d",  # YYYY/MM/DD
            "%d %B %Y",  # DD Month YYYY
            "%d %b %Y",  # DD Mon YYYY
        ]
        
        for fmt in date_formats:
            try:
                parsed = datetime.strptime(date_str.strip(), fmt)
                return {
                    "valid": True,
                    "parsed_date": parsed,
                    "format": fmt,
                    "iso_format": parsed.strftime("%Y-%m-%d")
                }
            except ValueError:
                continue
        
        return {
            "valid": False,
            "parsed_date": None,
            "reason": f"Could not parse date: {date_str}"
        }
    
    def validate_dates_logical(
        self,
        issue_date: Optional[datetime],
        expiry_date: Optional[datetime]
    ) -> Dict[str, Any]:
        """
        Validate logical consistency of dates.
        
        Checks:
        1. Issue date not in future
        2. Expiry date after issue date (if both present)
        3. Dates are reasonable (not too old/new)
        
        Args:
            issue_date: Parsed issue date
            expiry_date: Parsed expiry date
        
        Returns:
            Dictionary with validation results
        """
        today = datetime.now()
        validation_results = {
            "valid": True,
            "checks": {},
            "warnings": []
        }
        
        # Check issue date
        if issue_date:
            # Issue date should not be in future
            if issue_date > today:
                validation_results["valid"] = False
                validation_results["checks"]["issue_date_not_future"] = False
                validation_results["warnings"].append(
                    f"Issue date {issue_date.strftime('%Y-%m-%d')} is in the future"
                )
            else:
                validation_results["checks"]["issue_date_not_future"] = True
            
            # Issue date should not be too old (more than 100 years)
            if (today - issue_date).days > 36500:  # ~100 years
                validation_results["warnings"].append(
                    f"Issue date {issue_date.strftime('%Y-%m-%d')} is very old (>100 years)"
                )
        else:
            validation_results["checks"]["issue_date_not_future"] = None
        
        # Check expiry date
        if expiry_date:
            # Expiry date should be after issue date
            if issue_date and expiry_date <= issue_date:
                validation_results["valid"] = False
                validation_results["checks"]["expiry_after_issue"] = False
                validation_results["warnings"].append(
                    f"Expiry date {expiry_date.strftime('%Y-%m-%d')} is not after issue date"
                )
            else:
                validation_results["checks"]["expiry_after_issue"] = True
            
            # Expiry date should not be too far in future (more than 20 years)
            if (expiry_date - today).days > 7300:  # ~20 years
                validation_results["warnings"].append(
                    f"Expiry date {expiry_date.strftime('%Y-%m-%d')} is very far in future (>20 years)"
                )
        else:
            validation_results["checks"]["expiry_after_issue"] = None
        
        return validation_results
    
    def calculate_validity_status(
        self,
        issue_date: Optional[datetime],
        expiry_date: Optional[datetime],
        category: str
    ) -> Dict[str, Any]:
        """
        Calculate validity status based on dates and category rules.
        
        Args:
            issue_date: Parsed issue date
            expiry_date: Parsed expiry date
            category: Certificate category
        
        Returns:
            Dictionary with validity status and details
        """
        today = datetime.now()
        rule = self.validity_rules.get(category.lower(), {})
        
        has_expiry = rule.get("has_expiry", False)
        validity_years = rule.get("validity_years")
        renewal_days_before = rule.get("renewal_days_before", 30)
        
        # If category has no expiry rule
        if not has_expiry:
            # Just check issue date is valid
            if issue_date:
                if issue_date > today:
                    return {
                        "status": "invalid",
                        "rule_fired": f"{category}_no_expiry",
                        "explanation": f"{rule.get('description', 'Certificate does not expire')}, but issue date is in future",
                        "issue_date": issue_date.strftime("%Y-%m-%d") if issue_date else None,
                        "expiry_date": None,
                        "days_remaining": None
                    }
                else:
                    return {
                        "status": "valid",
                        "rule_fired": f"{category}_no_expiry",
                        "explanation": rule.get("description", "Certificate does not expire"),
                        "issue_date": issue_date.strftime("%Y-%m-%d") if issue_date else None,
                        "expiry_date": None,
                        "days_remaining": None
                    }
            else:
                return {
                    "status": "warning",
                    "rule_fired": f"{category}_no_expiry",
                    "explanation": f"{rule.get('description', 'Certificate does not expire')}, but issue date not found",
                    "issue_date": None,
                    "expiry_date": None,
                    "days_remaining": None
                }
        
        # Category has expiry rule
        # If expiry_date is provided, use it
        if expiry_date:
            days_remaining = (expiry_date - today).days
            
            if days_remaining < 0:
                # Expired
                return {
                    "status": "expired",
                    "rule_fired": f"{category}_expired",
                    "explanation": f"Certificate expired {abs(days_remaining)} days ago",
                    "issue_date": issue_date.strftime("%Y-%m-%d") if issue_date else None,
                    "expiry_date": expiry_date.strftime("%Y-%m-%d"),
                    "days_remaining": days_remaining,
                    "days_expired": abs(days_remaining)
                }
            elif days_remaining <= renewal_days_before:
                # Renewal required
                return {
                    "status": "renewal_required",
                    "rule_fired": f"{category}_renewal_required",
                    "explanation": f"Certificate expires in {days_remaining} days. Renewal required.",
                    "issue_date": issue_date.strftime("%Y-%m-%d") if issue_date else None,
                    "expiry_date": expiry_date.strftime("%Y-%m-%d"),
                    "days_remaining": days_remaining
                }
            else:
                # Valid
                return {
                    "status": "valid",
                    "rule_fired": f"{category}_valid",
                    "explanation": f"Certificate is valid. Expires in {days_remaining} days.",
                    "issue_date": issue_date.strftime("%Y-%m-%d") if issue_date else None,
                    "expiry_date": expiry_date.strftime("%Y-%m-%d"),
                    "days_remaining": days_remaining
                }
        
        # No expiry_date provided, calculate from issue_date and validity_years
        if issue_date and validity_years:
            calculated_expiry = issue_date + timedelta(days=validity_years * 365)
            days_remaining = (calculated_expiry - today).days
            
            if days_remaining < 0:
                return {
                    "status": "expired",
                    "rule_fired": f"{category}_expired_calculated",
                    "explanation": f"Certificate expired {abs(days_remaining)} days ago (calculated from issue date + {validity_years} years)",
                    "issue_date": issue_date.strftime("%Y-%m-%d"),
                    "expiry_date": calculated_expiry.strftime("%Y-%m-%d"),
                    "days_remaining": days_remaining,
                    "days_expired": abs(days_remaining),
                    "calculated_expiry": True
                }
            elif days_remaining <= renewal_days_before:
                return {
                    "status": "renewal_required",
                    "rule_fired": f"{category}_renewal_required_calculated",
                    "explanation": f"Certificate expires in {days_remaining} days (calculated). Renewal required.",
                    "issue_date": issue_date.strftime("%Y-%m-%d"),
                    "expiry_date": calculated_expiry.strftime("%Y-%m-%d"),
                    "days_remaining": days_remaining,
                    "calculated_expiry": True
                }
            else:
                return {
                    "status": "valid",
                    "rule_fired": f"{category}_valid_calculated",
                    "explanation": f"Certificate is valid. Expires in {days_remaining} days (calculated from issue date + {validity_years} years).",
                    "issue_date": issue_date.strftime("%Y-%m-%d"),
                    "expiry_date": calculated_expiry.strftime("%Y-%m-%d"),
                    "days_remaining": days_remaining,
                    "calculated_expiry": True
                }
        
        # Cannot determine status
        return {
            "status": "invalid",
            "rule_fired": f"{category}_invalid",
            "explanation": f"Cannot determine validity: issue_date or expiry_date required for {category} certificates",
            "issue_date": issue_date.strftime("%Y-%m-%d") if issue_date else None,
            "expiry_date": None,
            "days_remaining": None
        }
    
    def validate_expiry(
        self,
        issue_date_str: Optional[str],
        expiry_date_str: Optional[str],
        category: str
    ) -> Dict[str, Any]:
        """
        Main function to validate expiry.
        
        This is called by the verification pipeline.
        
        Args:
            issue_date_str: Issue date string (from field extraction)
            expiry_date_str: Expiry date string (from field extraction)
            category: Certificate category
        
        Returns:
            Dictionary with complete validation results
        """
        # Parse dates
        issue_validation = self.validate_date_format(issue_date_str) if issue_date_str else {"valid": False, "parsed_date": None}
        expiry_validation = self.validate_date_format(expiry_date_str) if expiry_date_str else {"valid": False, "parsed_date": None}
        
        issue_date = issue_validation.get("parsed_date")
        expiry_date = expiry_validation.get("parsed_date")
        
        # Validate logical consistency
        logical_validation = self.validate_dates_logical(issue_date, expiry_date)
        
        # Calculate validity status
        if logical_validation.get("valid"):
            validity_status = self.calculate_validity_status(issue_date, expiry_date, category)
        else:
            # Dates are logically invalid
            validity_status = {
                "status": "invalid",
                "rule_fired": f"{category}_invalid_dates",
                "explanation": "Date validation failed: " + "; ".join(logical_validation.get("warnings", [])),
                "issue_date": issue_date.strftime("%Y-%m-%d") if issue_date else None,
                "expiry_date": expiry_date.strftime("%Y-%m-%d") if expiry_date else None,
                "days_remaining": None
            }
        
        # Combine results
        return {
            "status": validity_status.get("status"),
            "rule_fired": validity_status.get("rule_fired"),
            "explanation": validity_status.get("explanation"),
            "issue_date": validity_status.get("issue_date"),
            "expiry_date": validity_status.get("expiry_date"),
            "days_remaining": validity_status.get("days_remaining"),
            "days_expired": validity_status.get("days_expired"),
            "calculated_expiry": validity_status.get("calculated_expiry", False),
            "date_validation": {
                "issue_date_valid": issue_validation.get("valid", False),
                "expiry_date_valid": expiry_validation.get("valid", False),
                "logical_validation": logical_validation
            },
            "category_rule": self.validity_rules.get(category.lower(), {})
        }
    
    def validate_from_extracted_fields(
        self,
        extracted_fields: Dict[str, Any],
        category: str
    ) -> Dict[str, Any]:
        """
        Validate expiry from extracted fields dictionary.
        
        Convenience function that extracts dates from field extraction result.
        
        Args:
            extracted_fields: Dictionary from field_extractor.extract_all_fields()
            category: Certificate category
        
        Returns:
            Validation result dictionary
        """
        issue_date = extracted_fields.get("issue_date")
        expiry_date = extracted_fields.get("expiry_date")
        
        return self.validate_expiry(issue_date, expiry_date, category)


# Global instance
_expiry_validator_instance: Optional[ExpiryValidator] = None


def get_expiry_validator() -> ExpiryValidator:
    """Get or create expiry validator instance (singleton)."""
    global _expiry_validator_instance
    
    if _expiry_validator_instance is None:
        _expiry_validator_instance = ExpiryValidator()
    
    return _expiry_validator_instance


def validate_expiry(
    issue_date_str: Optional[str],
    expiry_date_str: Optional[str],
    category: str
) -> Dict[str, Any]:
    """
    Convenience function to validate expiry.
    
    Args:
        issue_date_str: Issue date string
        expiry_date_str: Expiry date string
        category: Certificate category
    
    Returns:
        Validation result dictionary
    """
    validator = get_expiry_validator()
    return validator.validate_expiry(issue_date_str, expiry_date_str, category)
