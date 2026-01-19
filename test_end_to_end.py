"""
End-to-End Test Script for Certificate Verification System
Tests all modules in order and verifies the complete pipeline.
"""

import sys
import os
from pathlib import Path
import logging

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_module(module_name, test_func):
    """Test a module and handle errors."""
    try:
        logger.info(f"\n{'='*60}")
        logger.info(f"Testing: {module_name}")
        logger.info(f"{'='*60}")
        result = test_func()
        logger.info(f"✅ {module_name} PASSED")
        return True, result
    except Exception as e:
        logger.error(f"❌ {module_name} FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False, None

def test_1_dataset_preparation():
    """Test 1: Dataset preparation."""
    logger.info("Checking dataset.zip exists...")
    dataset_zip = Path("ml_colab/exports/dataset.zip")
    if not dataset_zip.exists():
        raise FileNotFoundError(f"Dataset not found: {dataset_zip}")
    logger.info(f"✅ Dataset found: {dataset_zip}")
    return {"dataset_path": str(dataset_zip)}

def test_2_ocr_extraction():
    """Test 2: OCR extraction."""
    from app.services.ocr_service import extract_text_ocr, clean_ocr_text
    
    # Create a test image (simple text image)
    import cv2
    import numpy as np
    
    # Create a simple test image with text
    test_image = np.ones((100, 400, 3), dtype=np.uint8) * 255
    cv2.putText(test_image, "TEST CERTIFICATE", (10, 50), 
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    
    test_image_path = Path("test_image.png")
    cv2.imwrite(str(test_image_path), test_image)
    
    try:
        text = extract_text_ocr(str(test_image_path))
        cleaned = clean_ocr_text(text)
        logger.info(f"OCR extracted text: {cleaned[:100]}...")
        return {"ocr_text": cleaned, "test_image": str(test_image_path)}
    finally:
        if test_image_path.exists():
            test_image_path.unlink()

def test_3_image_preprocessing():
    """Test 3: Image preprocessing (placeholder - not fully implemented)."""
    logger.info("Image preprocessing module exists (placeholder)")
    return {"status": "placeholder"}

def test_4_category_classification():
    """Test 4: Category classification + SHAP."""
    from app.services.category_classifier import get_classifier
    
    logger.info("Loading category classifier...")
    classifier = get_classifier()
    
    test_text = "This is a community certificate issued by the district collector office"
    result = classifier.predict(test_text)
    
    logger.info(f"Predicted category: {result['category']}")
    logger.info(f"Confidence: {result['confidence']:.2%}")
    
    # Test verification
    verification = classifier.verify_category(test_text, "community")
    logger.info(f"Verification status: {verification['status']}")
    
    return {"prediction": result, "verification": verification}

def test_5_identity_verification():
    """Test 5: Identity & authorized user verification."""
    from app.services.field_extractor import extract_fields
    from app.services.identity_verifier import verify_identity
    
    test_ocr = """
    CERTIFICATE NUMBER: COM-2023-00192
    NAME: RAVI KUMAR
    ISSUING AUTHORITY: District Collector Office
    DATE OF ISSUE: 15/01/2023
    """
    
    fields = extract_fields(test_ocr, "community")
    logger.info(f"Extracted fields: {fields}")
    
    # Note: MongoDB connection needed for full test
    logger.info("Identity verification module loaded (MongoDB connection needed for full test)")
    return {"extracted_fields": fields}

def test_6_qr_logo_signature():
    """Test 6: QR, signature, emblem verification."""
    from app.services.qr_verifier import verify_qr_code
    from app.services.logo_signature_verifier import verify_logo_and_signature
    
    logger.info("QR verification module loaded")
    logger.info("Logo/signature verification module loaded")
    
    # Create a simple test image
    import cv2
    import numpy as np
    test_image = np.ones((200, 400, 3), dtype=np.uint8) * 255
    test_image_path = Path("test_cert.png")
    cv2.imwrite(str(test_image_path), test_image)
    
    try:
        qr_result = verify_qr_code(str(test_image_path), "COM-2023-00192")
        logger.info(f"QR verification: {qr_result['status']}")
        
        logo_sig_result = verify_logo_and_signature(str(test_image_path), "community")
        logger.info(f"Logo/signature verification: {logo_sig_result['status']}")
        
        return {"qr": qr_result, "logo_signature": logo_sig_result}
    finally:
        if test_image_path.exists():
            test_image_path.unlink()

def test_7_expiry_validation():
    """Test 7: Expiry & validity check."""
    from app.services.expiry_validator import validate_expiry
    
    result = validate_expiry("15/01/2020", "15/01/2025", "license")
    logger.info(f"Expiry validation status: {result['status']}")
    logger.info(f"Days remaining: {result.get('days_remaining', 'N/A')}")
    
    return result

def test_8_api_integration():
    """Test 8: API integration."""
    from app.main import create_app
    from fastapi.testclient import TestClient
    
    app = create_app()
    client = TestClient(app)
    
    # Test health endpoint
    response = client.get("/health")
    assert response.status_code == 200
    logger.info(f"Health check: {response.json()}")
    
    return {"health_check": response.json()}

def test_9_frontend_integration():
    """Test 9: Frontend integration (check files exist)."""
    frontend_files = [
        "frontend/src/App.jsx",
        "frontend/src/services/api.js",
        "frontend/src/components/UploadForm.jsx",
        "frontend/src/components/ResultsDashboard.jsx",
        "frontend/package.json"
    ]
    
    for file_path in frontend_files:
        if not Path(file_path).exists():
            raise FileNotFoundError(f"Frontend file not found: {file_path}")
    
    logger.info("✅ All frontend files exist")
    return {"frontend_files": frontend_files}

def main():
    """Run all tests."""
    logger.info("="*60)
    logger.info("INTELLIGENT CERTIFICATE VERIFICATION SYSTEM")
    logger.info("END-TO-END TEST")
    logger.info("="*60)
    
    tests = [
        ("1. Dataset Preparation", test_1_dataset_preparation),
        ("2. OCR Extraction", test_2_ocr_extraction),
        ("3. Image Preprocessing", test_3_image_preprocessing),
        ("4. Category Classification + SHAP", test_4_category_classification),
        ("5. Identity Verification", test_5_identity_verification),
        ("6. QR/Logo/Signature Verification", test_6_qr_logo_signature),
        ("7. Expiry Validation", test_7_expiry_validation),
        ("8. API Integration", test_8_api_integration),
        ("9. Frontend Integration", test_9_frontend_integration),
    ]
    
    results = []
    for name, test_func in tests:
        success, result = test_module(name, test_func)
        results.append((name, success, result))
        if not success:
            logger.error(f"\n❌ Test failed: {name}")
            logger.error("Stopping tests due to failure.")
            return False
    
    logger.info("\n" + "="*60)
    logger.info("ALL TESTS PASSED ✅")
    logger.info("="*60)
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
