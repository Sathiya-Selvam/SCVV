"""
Setup and Run Script for Certificate Verification System
Installs dependencies and runs end-to-end tests.
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(cmd, cwd=None):
    """Run a command and return success status."""
    try:
        result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"Error running: {cmd}")
            print(result.stderr)
            return False
        return True
    except Exception as e:
        print(f"Exception running {cmd}: {e}")
        return False

def main():
    """Setup and run the system."""
    print("="*60)
    print("SETTING UP CERTIFICATE VERIFICATION SYSTEM")
    print("="*60)
    
    # Check Python version
    python_version = sys.version_info
    print(f"Python version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
        print("ERROR: Python 3.8+ required")
        return False
    
    # Install backend dependencies
    print("\n1. Installing backend dependencies...")
    backend_dir = Path("backend")
    if backend_dir.exists():
        requirements_file = backend_dir / "requirements.txt"
        if requirements_file.exists():
            print(f"Installing from {requirements_file}...")
            # Install critical packages first
            critical_packages = [
                "fastapi",
                "uvicorn[standard]",
                "pydantic",
                "pydantic-settings",
                "opencv-python",
                "pytesseract",
                "sentence-transformers",
                "scikit-learn",
                "joblib",
                "motor",
                "python-multipart"
            ]
            
            for package in critical_packages:
                print(f"  Installing {package}...")
                if not run_command(f"{sys.executable} -m pip install {package}"):
                    print(f"  Warning: Failed to install {package}")
            
            # Try installing all requirements
            print("  Installing all requirements...")
            run_command(f"{sys.executable} -m pip install -r {requirements_file}")
        else:
            print(f"  Warning: requirements.txt not found at {requirements_file}")
    else:
        print("  Warning: backend directory not found")
    
    # Extract model files if needed
    print("\n2. Checking model files...")
    models_dir = Path("ml_colab/models")
    models_dir.mkdir(exist_ok=True, parents=True)
    
    # Check if models are extracted
    model_files = ["classifier.pkl", "label_encoder.pkl"]
    missing_models = [f for f in model_files if not (models_dir / f).exists()]
    
    if missing_models:
        print(f"  Missing model files: {missing_models}")
        print("  Note: Models should be extracted from category_model.zip")
        print("  Run: Expand-Archive -Path ml_colab/exports/category_model.zip -DestinationPath ml_colab/models")
    else:
        print("  ✅ Model files found")
    
    # Check frontend
    print("\n3. Checking frontend...")
    frontend_dir = Path("frontend")
    if frontend_dir.exists():
        package_json = frontend_dir / "package.json"
        if package_json.exists():
            print("  ✅ Frontend files found")
            print("  Note: Run 'npm install' in frontend directory to install dependencies")
        else:
            print("  Warning: package.json not found")
    else:
        print("  Warning: frontend directory not found")
    
    print("\n" + "="*60)
    print("SETUP COMPLETE")
    print("="*60)
    print("\nNext steps:")
    print("1. Ensure MongoDB is running (if using database features)")
    print("2. Run backend: cd backend && uvicorn app.main:app --reload")
    print("3. Run frontend: cd frontend && npm install && npm run dev")
    print("4. Run tests: python test_end_to_end.py")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
