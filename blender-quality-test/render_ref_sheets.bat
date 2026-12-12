@echo off
cd /d "%~dp0"
echo === Rendering 7 Real Blender Reference Stills (Characters + All 5 Shots) ===
python render_local.py --ref-sheets
pause
