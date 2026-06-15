$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
New-Item -ItemType Directory -Force data | Out-Null
& ".\.venv\Scripts\python.exe" -m uvicorn telescope_gtm.api:app --host 127.0.0.1 --port 8000 *> ".\data\uvicorn.combined.log"
