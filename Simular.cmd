@echo off
cd /d "%~dp0"
start "" "%LOCALAPPDATA%\Programs\ADI\LTspice\LTspice.exe" "%~dp0revisao09\simulacao\Fonte_LTspice.cir"
