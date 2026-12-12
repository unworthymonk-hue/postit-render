@echo off
cd /d "%~dp0"
echo === Rendering 10s Character & Background Action Preview v3 (540x960) ===
python render_local.py --preview --burn-captions
pause
