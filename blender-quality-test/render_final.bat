@echo off
cd /d "%~dp0"
echo === Rendering Full 1080x1920 Studio Quality Test Preview v2 ===
python render_local.py --final --burn-captions
pause
