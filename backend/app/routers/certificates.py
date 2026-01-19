"""
Certificate Verification API Router

Why this router exists:
- Academic: Shows REST API design and FastAPI usage
- Industry: Separates API endpoints from business logic (best practice)
"""

import uuid
from pathlib import Path
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status
from fastapi.responses import FileResponse
import logging

from app.services.orchestrator import get_orchestrator
from app.services.file_handler import save_uploaded_file, validate_file
from app.schemas.certificate import VerificationResponse, HistoryResponse, CertificateHistoryItem
from app.core.settings import settings
from app.db.mongo import MongoDB

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/certificates", tags=["certificates"])


@router.post("/verify", response_model=VerificationResponse, status_code=status.HTTP_200_OK)
async def verify_certificate(
    file: UploadFile = File(..., description="Certificate image or PDF file"),
    selected_category: str = Form(..., description="Selected certificate category")
):
    """
    Verify a certificate by running the complete verification pipeline.
    
    This endpoint:
    1. Uploads and validates the file
    2. Runs OCR extraction
    3. Performs all 4 verification checks
    4. Calculates risk score
    5. Stores result in MongoDB
    6. Returns complete verification result
    
    Args:
        file: Certificate image/PDF file
        selected_category: User-selected category (community, income, birth, license, education)
    
    Returns:
        Complete verification result with all checks and explanations
    """
    try:
        # Validate file
        validation_result = validate_file(file)
        if not validation_result["valid"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=validation_result["reason"]
            )
        
        # Validate category
        valid_categories = ["community", "income", "birth", "license", "education"]
        if selected_category.lower() not in valid_categories:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid category. Must be one of: {', '.join(valid_categories)}"
            )
        
        # Save uploaded file
        certificate_id = str(uuid.uuid4())
        saved_path = await save_uploaded_file(file, certificate_id)
        
        # Run verification pipeline
        orchestrator = get_orchestrator()
        result = await orchestrator.run_verification_pipeline(
            saved_path,
            selected_category.lower(),
            certificate_id
        )
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in verify_certificate endpoint: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Verification failed: {str(e)}"
        )


@router.get("/{certificate_id}", response_model=VerificationResponse)
async def get_certificate_result(certificate_id: str):
    """
    Get verification result by certificate ID.
    
    Args:
        certificate_id: UUID of the certificate
    
    Returns:
        Complete verification result
    """
    try:
        db = MongoDB.db()
        certificates_collection = db["certificates"]
        extracted_fields_collection = db["extracted_fields"]
        verification_results_collection = db["verification_results"]
        
        # Get certificate metadata
        certificate = await certificates_collection.find_one({"certificate_id": certificate_id})
        if not certificate:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Certificate {certificate_id} not found"
            )
        
        # Get extracted fields
        extracted_fields_doc = await extracted_fields_collection.find_one({"certificate_id": certificate_id})
        extracted_fields = extracted_fields_doc or {}
        
        # Get verification results
        verification_doc = await verification_results_collection.find_one({"certificate_id": certificate_id})
        if not verification_doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Verification result for {certificate_id} not found"
            )
        
        # Combine results
        result = {
            "certificate_id": certificate_id,
            "selected_category": certificate.get("selected_category", ""),
            "extracted_fields": {
                "name": extracted_fields.get("name"),
                "certificate_number": extracted_fields.get("certificate_number"),
                "issuing_authority": extracted_fields.get("issuing_authority"),
                "issue_date": extracted_fields.get("issue_date"),
                "expiry_date": extracted_fields.get("expiry_date")
            },
            "checks": {
                "category_verification": verification_doc.get("category_verification", {}),
                "identity_verification": verification_doc.get("identity_verification", {}),
                "forgery_detection": verification_doc.get("forgery_detection", {}),
                "expiry_check": verification_doc.get("expiry_check", {})
            },
            "overall_status": verification_doc.get("overall_status", "unknown"),
            "risk_score": verification_doc.get("risk_score", 0),
            "created_at": verification_doc.get("created_at", datetime.now())
        }
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting certificate result: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve result: {str(e)}"
        )


@router.get("/{certificate_id}/evidence/{filename}")
async def get_evidence_file(certificate_id: str, filename: str):
    """
    Get evidence image file (overlay, heatmap, etc.).
    
    Args:
        certificate_id: UUID of the certificate
        filename: Name of evidence file (e.g., overlay.png)
    
    Returns:
        Image file
    """
    try:
        evidence_path = Path("backend/evidence") / certificate_id / filename
        
        if not evidence_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Evidence file {filename} not found for certificate {certificate_id}"
            )
        
        return FileResponse(
            str(evidence_path),
            media_type="image/png",
            filename=filename
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting evidence file: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve evidence file: {str(e)}"
        )


@router.get("/history/list", response_model=HistoryResponse)
async def get_verification_history(limit: int = 20):
    """
    Get recent verification history.
    
    Args:
        limit: Maximum number of results to return (default: 20)
    
    Returns:
        List of recent verification results
    """
    try:
        db = MongoDB.db()
        verification_results_collection = db["verification_results"]
        
        # Get recent results
        cursor = verification_results_collection.find().sort("created_at", -1).limit(limit)
        results = await cursor.to_list(length=limit)
        
        items = []
        for doc in results:
            items.append(CertificateHistoryItem(
                certificate_id=doc.get("certificate_id", ""),
                selected_category=doc.get("category_verification", {}).get("selected_category", ""),
                overall_status=doc.get("overall_status", "unknown"),
                risk_score=doc.get("risk_score", 0),
                created_at=doc.get("created_at", datetime.now())
            ))
        
        return HistoryResponse(items=items, total=len(items))
    
    except Exception as e:
        logger.error(f"Error getting verification history: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve history: {str(e)}"
        )
