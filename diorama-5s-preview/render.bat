@echo off
REM Windows one-command render. Usage: render.bat [--weather=HEAVY_SNOW] [--gpu]
cd /d "%~dp0"
where ffmpeg >nul 2>nul || (echo FFmpeg not found on PATH. Install it and retry. & exit /b 1)
if not exist node_modules (call npm install || exit /b 1)
call npx playwright install chromium || exit /b 1
call npm run render -- %*
