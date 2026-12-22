@echo off
REM Starts the bridge between the local Ollama model and Tor Browser MCP.
cd /d "C:\Users\sovte\Tor-Browser-MCP"
".venv\Scripts\python.exe" bridge.py
pause
