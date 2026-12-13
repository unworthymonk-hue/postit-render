@echo off
setlocal
set RES=%1
if "%RES%"=="" set RES=1080p
set ASPECT=%2
if "%ASPECT%"=="" set ASPECT=9:16
set ASPECT_SAFE=%ASPECT::=x%
set OUT_FILE=out\midnight_diner_demo_%RES%_%ASPECT_SAFE%.mp4

echo Rendering ToonCraft 3D-EEVEE Demo (%RES%, %ASPECT%) -^> %OUT_FILE%
blender --background --python build_demo_10s.py -- --render --res %RES% --aspect %ASPECT% --out "%OUT_FILE%"
