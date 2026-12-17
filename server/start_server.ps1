# Start the CodePatcher detection server for the demo.
# Put this file in D:\LLM CODE PATCHER\server\ and run:   .\start_server.ps1
Set-Location $PSScriptRoot
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned -Force
.\venv\Scripts\Activate.ps1

if (Test-Path .\keys.ps1) {
    . .\keys.ps1          # sets $env:GEMINI_API_KEY / $env:GROQ_API_KEY / $env:OPENAI_API_KEY
} else {
    Write-Host "keys.ps1 not found - detection will work, but /patch (AI fixes) needs API keys." -ForegroundColor Yellow
    Write-Host "Copy keys_template.ps1 to keys.ps1 and fill in your keys." -ForegroundColor Yellow
}

# No --reload on purpose: with --reload, saving ANY file in this folder (even a demo .py)
# restarts the server and reloads the model, which made the demo flaky.
python -m uvicorn main_v2:app --port 8000
