@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
set LITELLM_LOCAL_MODEL_COST_MAP=True
if /i "%~1"=="ollama" (
 set OPENAI_API_BASE=http://127.0.0.1:11434/v1
 set OPENAI_BASE_URL=http://127.0.0.1:11434/v1
 set OPENAI_API_KEY=ollama
)
.venv\Scripts\python.exe -u interactive_app.py --host 127.0.0.1 --port 8080
