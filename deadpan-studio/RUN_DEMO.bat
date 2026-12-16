@echo off
cd /d "%~dp0"
echo.
echo   Deadpan Studio: 10-second quality test. The first pictures appear quickly,
echo   then the video renders. Watch the frame counter in this window.
echo.
call studio.bat demo
if errorlevel 1 goto fail
echo.
echo   Done. Open the folder  projects\demo  (preview.html and demo_10s.mp4).
pause
exit /b 0
:fail
echo.
echo   Something went wrong. Copy the text above and send it back.
pause
exit /b 1
