@echo off
cd /d "%~dp0"
echo === Rendering 10s Character & Background Action Final v3 (1080x1920) ===
python render_local.py --final --burn-captions
pause
