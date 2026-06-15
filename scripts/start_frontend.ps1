$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
New-Item -ItemType Directory -Force data | Out-Null
& npm run dev *> ".\data\vite.combined.log"
