@echo off
title TERRA AI - Real-Time Voice-to-Voice Companion
color 0D
echo ======================================================================
echo   🎙️ TERRA AI - REAL-TIME VOICE-TO-VOICE COMPANION 🎙️
echo   Speak naturally in English, தமிழ் (Tamil), or Tanglish!
echo   TERRA listens, understands, and speaks back aloud in your language.
echo ======================================================================
echo.
if exist "C:\Users\HP\AppData\Local\Python\pythoncore-3.14-64\python.exe" (
    "C:\Users\HP\AppData\Local\Python\pythoncore-3.14-64\python.exe" voice_chat.py
) else (
    python voice_chat.py
)
pause
