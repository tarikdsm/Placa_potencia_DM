@echo off
cd /d "%~dp0"
start "" "%~dp0.local\KiCad\bin\pcbnew.exe" "%~dp0kicad\Mapa_DM.kicad_pcb"
