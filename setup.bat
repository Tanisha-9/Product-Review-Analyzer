@echo off
title Amazon Sentiment Analyzer - Setup
color 0A

echo.
echo  =====================================================
echo   AMAZON PRODUCT REVIEW SENTIMENT ANALYZER
echo   One-time Setup Script
echo  =====================================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo  [ERROR] Python not found. Please install Python 3.9+
    echo  Download: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo  [1/4] Python found. Installing dependencies...
echo.
cd /d "%~dp0"
pip install -r requirements.txt
if errorlevel 1 (
    echo  [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)

echo.
echo  [2/4] Downloading NLTK data...
python -c "import nltk; nltk.download('stopwords', quiet=True); nltk.download('punkt', quiet=True); print('  NLTK data ready.')"

echo.
echo  [3/4] Creating model directory...
if not exist "backend\model\saved_model" mkdir "backend\model\saved_model"
echo  Model directory ready.

echo.
echo  [4/4] Setup complete!
echo.
echo  =====================================================
echo   NEXT STEPS:
echo.
echo   1. Start the API server:
echo      Double-click  start_server.bat
echo      or run:  cd backend ^& python app.py
echo.
echo   2. Open the dashboard:
echo      Open  frontend\index.html  in your browser
echo.
echo   3. (Optional) Train the ML model for higher accuracy:
echo      cd backend
echo      python data\download_dataset.py
echo      python model\train.py
echo  =====================================================
echo.
pause
