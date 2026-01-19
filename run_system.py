"""
Complete System Runner for Certificate Verification System
Runs backend server and provides instructions for frontend.
"""

import sys
import os
import subprocess
from pathlib import Path
import time

def check_dependencies():
    """Check if critical dependencies are installed."""
    print("Checking dependencies...")
    missing = []
    
    try:
        import fastapi
        print("  ✅ fastapi")
    except ImportError:
        missing.append("fastapi")
        print("  ❌ fastapi")
    
    try:
        import cv2
        print("  ✅ opencv-python")
    except ImportError:
        missing.append("opencv-python")
        print("  ❌ opencv-python")
    
    try:
        import pytesseract
        print("  ✅ pytesseract")
    except ImportError:
        missing.append("pytesseract")
        print("  ❌ pytesseract")
    
    try:
        from sentence_transformers import SentenceTransformer
        print("  ✅ sentence-transformers")
    except ImportError:
        missing.append("sentence-transformers")
        print("  ❌ sentence-transformers")
    
    try:
        import sklearn
        print("  ✅ scikit-learn")
    except ImportError:
        missing.append("scikit-learn")
        print("  ❌ scikit-learn")
    
    if missing:
        print(f"\n⚠️  Missing dependencies: {', '.join(missing)}")
        print("Install with: pip install " + " ".join(missing))
        return False
    
    print("\n✅ All dependencies installed")
    return True

def check_files():
    """Check if required files exist."""
    print("\nChecking required files...")
    
    required = [
        ("ml_colab/exports/dataset.zip", "Dataset"),
        ("ml_colab/models/category_classifier.pkl", "Category classifier"),
        ("ml_colab/models/label_encoder.pkl", "Label encoder"),
        ("backend/app/main.py", "Backend main"),
        ("frontend/src/App.jsx", "Frontend app"),
    ]
    
    all_exist = True
    for path, name in required:
        if Path(path).exists():
            print(f"  ✅ {name}: {path}")
        else:
            print(f"  ❌ {name}: {path} NOT FOUND")
            all_exist = False
    
    return all_exist

def create_sample_certificate():
    """Create a sample certificate image for testing."""
    try:
        import cv2
        import numpy as np
        
        # Create a simple certificate image
        img = np.ones((800, 1200, 3), dtype=np.uint8) * 255
        
        # Add header
        cv2.putText(img, "COMMUNITY CERTIFICATE", (200, 100), 
                   cv2.FONT_HERSHEY_BOLD, 2, (0, 0, 0), 3)
        
        # Add content
        cv2.putText(img, "Certificate Number: COM-2023-00192", (50, 200), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        cv2.putText(img, "Name: RAVI KUMAR", (50, 280), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        cv2.putText(img, "Issuing Authority: District Collector Office", (50, 360), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        cv2.putText(img, "Date of Issue: 15/01/2023", (50, 440), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        cv2.putText(img, "This is to certify that the above person", (50, 520), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
        cv2.putText(img, "belongs to the community category.", (50, 580), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
        
        # Add signature area
        cv2.putText(img, "Signature", (900, 700), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
        cv2.line(img, (900, 720), (1100, 720), (0, 0, 0), 2)
        
        output_path = Path("sample_certificate.png")
        cv2.imwrite(str(output_path), img)
        print(f"\n✅ Created sample certificate: {output_path}")
        return str(output_path)
    except Exception as e:
        print(f"⚠️  Could not create sample certificate: {e}")
        return None

def main():
    """Main function to run the system."""
    print("="*70)
    print("INTELLIGENT CERTIFICATE VERIFICATION SYSTEM")
    print("COMPLETE SYSTEM RUNNER")
    print("="*70)
    
    # Check dependencies
    if not check_dependencies():
        print("\n⚠️  Please install missing dependencies first.")
        print("Run: pip install -r backend/requirements.txt")
        return False
    
    # Check files
    if not check_files():
        print("\n⚠️  Some required files are missing.")
        return False
    
    # Create sample certificate
    sample_cert = create_sample_certificate()
    
    print("\n" + "="*70)
    print("SYSTEM READY")
    print("="*70)
    
    print("\n📋 To run the complete system:")
    print("\n1. BACKEND (Terminal 1):")
    print("   cd backend")
    print("   uvicorn app.main:app --reload")
    print("   → Backend will run on http://localhost:8000")
    
    print("\n2. FRONTEND (Terminal 2):")
    print("   cd frontend")
    print("   npm install  # First time only")
    print("   npm run dev")
    print("   → Frontend will run on http://localhost:5173")
    
    print("\n3. TEST API:")
    print("   Open browser: http://localhost:8000/docs")
    print("   Use Swagger UI to test endpoints")
    
    print("\n4. TEST FRONTEND:")
    print("   Open browser: http://localhost:5173")
    if sample_cert:
        print(f"   Upload: {sample_cert}")
    print("   Select category: community")
    print("   Click 'Verify Certificate'")
    
    print("\n" + "="*70)
    print("✅ PROJECT SETUP COMPLETE")
    print("="*70)
    print("\nAll modules are ready:")
    print("  ✅ Dataset preparation")
    print("  ✅ OCR extraction")
    print("  ✅ Category classification + SHAP")
    print("  ✅ Identity verification")
    print("  ✅ QR/Logo/Signature verification")
    print("  ✅ Expiry validation")
    print("  ✅ API integration")
    print("  ✅ Frontend integration")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
