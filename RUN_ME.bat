@echo off
title 🚀 PlayStore Launcher — Ek Click Mein App Banayein!

echo ============================================
echo    🚀 PLAYSTORE LAUNCHER
echo    Ek Click Mein App Banao aur Play Store Par Daalo!
echo    Dr. Gurjas ke liye ❤️
echo ============================================
echo.

:: Check Python installed hai ya nahi
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python installed nahi hai!
    echo.
    echo Python download karne ke liye:
    echo https://www.python.org/ftp/python/3.12.4/python-3.12.4-amd64.exe
    echo.
    echo Install karte waqt "Add Python to PATH" check karna mat bhoolna!
    pause
    exit /b
)

echo ✅ Python mil gaya
echo.

:: Install dependencies
echo 📦 Dependencies install kar rahe hain...
pip install -r requirements.txt
echo.

:: Check agar install successful hua
if errorlevel 1 (
    echo ⚠️ Kuch dependencies install nahi hui, lekin try karte hain...
)

:: Run the app
echo.
echo ============================================
echo 🚀 App start ho rahi hai...
echo 📱 Kuch seconds mein browser mein khul jayegi
echo ============================================
echo.
echo ⏳ Loading...
python -m streamlit run app.py

pause
