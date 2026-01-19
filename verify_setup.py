"""
Setup Verification Script
Run this to check if your environment is properly configured
"""
import sys
import subprocess
from pathlib import Path

def check_python():
    """Check Python version"""
    print("🐍 Checking Python...")
    version = sys.version_info
    if version.major == 3 and version.minor in [10, 11]:
        print(f"   ✅ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"   ❌ Python {version.major}.{version.minor}.{version.micro} - Need 3.10 or 3.11")
        return False

def check_package(package_name, import_name=None):
    """Check if a Python package is installed"""
    if import_name is None:
        import_name = package_name
    try:
        __import__(import_name)
        print(f"   ✅ {package_name} - OK")
        return True
    except ImportError:
        print(f"   ❌ {package_name} - NOT INSTALLED")
        return False

def check_tesseract():
    """Check if Tesseract is accessible"""
    print("🔍 Checking Tesseract OCR...")
    try:
        import pytesseract
        # Try to get version
        version = pytesseract.get_tesseract_version()
        print(f"   ✅ Tesseract {version} - OK")
        return True
    except Exception as e:
        print(f"   ⚠️  Tesseract - Check path in config.py: {e}")
        return False

def check_mongodb():
    """Check MongoDB connection"""
    print("🗄️  Checking MongoDB...")
    try:
        from pymongo import MongoClient
        client = MongoClient("mongodb://localhost:27017", serverSelectionTimeoutMS=2000)
        client.server_info()  # Force connection
        print("   ✅ MongoDB - Connected")
        return True
    except Exception as e:
        print(f"   ❌ MongoDB - Cannot connect: {e}")
        print("   💡 Make sure MongoDB service is running")
        return False

def check_directories():
    """Check if required directories exist"""
    print("📁 Checking directories...")
    required_dirs = [
        "backend",
        "frontend",
        "ml_colab",
        "uploads",
        "docs"
    ]
    all_ok = True
    for dir_name in required_dirs:
        if Path(dir_name).exists():
            print(f"   ✅ {dir_name}/ - OK")
        else:
            print(f"   ❌ {dir_name}/ - MISSING")
            all_ok = False
    return all_ok

def main():
    """Run all checks"""
    print("=" * 60)
    print("🔧 CERTIFICATE VERIFICATION SYSTEM - SETUP VERIFICATION")
    print("=" * 60)
    print()
    
    results = []
    
    # Python version
    results.append(("Python Version", check_python()))
    print()
    
    # Python packages
    print("📦 Checking Python packages...")
    packages = [
        ("fastapi", "fastapi"),
        ("uvicorn", "uvicorn"),
        ("pymongo", "pymongo"),
        ("pytesseract", "pytesseract"),
        ("opencv-python", "cv2"),
        ("Pillow", "PIL"),
        ("transformers", "transformers"),
        ("sentence-transformers", "sentence_transformers"),
        ("scikit-learn", "sklearn"),
        ("shap", "shap"),
        ("numpy", "numpy"),
        ("pandas", "pandas"),
    ]
    
    for pkg_name, import_name in packages:
        results.append((pkg_name, check_package(pkg_name, import_name)))
    print()
    
    # Tesseract
    results.append(("Tesseract OCR", check_tesseract()))
    print()
    
    # MongoDB
    results.append(("MongoDB", check_mongodb()))
    print()
    
    # Directories
    results.append(("Directories", check_directories()))
    print()
    
    # Summary
    print("=" * 60)
    print("📊 SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    print()
    print(f"Total: {passed}/{total} checks passed")
    
    if passed == total:
        print("🎉 All checks passed! You're ready for Step 2.")
    else:
        print("⚠️  Some checks failed. Please fix them before proceeding.")
        print("📖 See ENVIRONMENT_SETUP.md for installation instructions.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
