@echo off
echo Starting Certificate Verification Backend...
cd backend
python -m uvicorn app.main:app --reload
pause
