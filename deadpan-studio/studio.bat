@echo off
setlocal
cd /d "%~dp0"
if defined BLENDER goto run
set "PF=%ProgramFiles%\Blender Foundation"
for /f "delims=" %%D in ('dir /b /ad /o-n "%PF%" 2^>nul') do if exist "%PF%\%%D\blender.exe" (set "BLENDER=%PF%\%%D\blender.exe" & goto run)
set "STEAM=%ProgramFiles(x86)%\Steam\steamapps\common\Blender\blender.exe"
if exist "%STEAM%" (set "BLENDER=%STEAM%" & goto run)
where blender >nul 2>nul && (set "BLENDER=blender" & goto run)
echo.
echo   Blender was not found. Install it free from https://www.blender.org/download/
echo   (version 4.5 LTS or newer), then run this again.
echo   Installed somewhere unusual? Set BLENDER to the full path of blender.exe.
exit /b 1
:run
"%BLENDER%" -b --factory-startup --python-exit-code 1 -P run.py -- %*
exit /b %errorlevel%
