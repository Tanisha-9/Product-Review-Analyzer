@echo off
title Amazon Sentiment Analyzer - API Server
color 0B

echo.
echo  =====================================================
echo   AMAZON PRODUCT REVIEW SENTIMENT ANALYZER
echo   Starting Flask API Server...
echo  =====================================================
echo.
echo  API will be available at:  http://localhost:5000
echo  Open frontend\index.html   in your browser
echo.
echo  Press Ctrl+C to stop the server.
echo  =====================================================
echo.

cd /d "%~dp0backend"
python app.py

if errorlevel 1 (
    echo.
    echo  [ERROR] Server failed to start. Common fixes:
    echo.
    echo  1. Run setup.bat first to install dependencies
    echo  2. Make sure port 5000 is not already in use:
    echo     netstat -ano ^| findstr :5000
    echo  3. Check that Python is in your PATH
    echo.
    pause
)
