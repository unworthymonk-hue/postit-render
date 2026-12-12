@echo off
cd /d "%~dp0"
echo === Rendering Fast 540x960 Quality Test Preview v2 ===
python render_local.py --preview --burn-captions
pause
