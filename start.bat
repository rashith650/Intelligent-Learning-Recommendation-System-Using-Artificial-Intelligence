@echo off
title EduPulse AI - Intelligent Learning Recommendation System
cd /d "%~dp0"
echo Starting EduPulse AI on http://127.0.0.1:8000 ...
echo Interactive Swagger API Docs: http://127.0.0.1:8000/docs
start "" http://127.0.0.1:8000
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --reload
pause
