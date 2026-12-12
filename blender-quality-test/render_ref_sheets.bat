@echo off
cd /d "%~dp0"
echo === Rendering 6 Real Blender Reference Stills (Characters + 4 Scenes) ===
python render_local.py --ref-sheets
pause
