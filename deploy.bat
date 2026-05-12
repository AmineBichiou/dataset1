@echo off
REM Quick deployment script for Railway (Windows)
REM Usage: deploy.bat

echo.
echo 🚀 Real Estate Recommendation System - Railway Deployment
echo ============================================================
echo.

REM Check Python version
python --version
echo ✓ Python installed
echo.

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt
echo ✓ Dependencies installed
echo.

REM Train the model
echo Training the model (this may take 1-2 minutes)...
python train_model.py
echo ✓ Model trained and saved
echo.

REM Test locally
echo Starting local server (Ctrl+C to stop)...
echo Test at: http://localhost:5000/health
echo.

python app.py
pause
