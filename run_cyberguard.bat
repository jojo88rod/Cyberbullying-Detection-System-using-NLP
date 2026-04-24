@echo off
TITLE CyberGuard Auto-Launcher
echo Starting CyberGuard Server...
cd /d "c:\Users\joelv\CYBERBULLING"

:: Start the Flask server in a separate background window
start /min "CyberGuard Server" python app.py

echo Waiting for server to initialize (5s)...
timeout /t 5 /nobreak > NUL

echo Opening CyberGuard Website...
start http://localhost:5000

echo Done! CyberGuard is now running.
exit
