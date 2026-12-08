# 打包成单目录 exe（PyInstaller），再用 Inno Setup 生成安装包。
# 用法：powershell -ExecutionPolicy Bypass -File packaging\build.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$py = "$env:USERPROFILE\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"

Push-Location $root
& $py -m PyInstaller --noconfirm --clean --windowed `
  --name RestoreAgent `
  --add-data "rs_agent\static;rs_agent\static" `
  --add-data "cases;cases" `
  --hidden-import opendssdirect `
  --collect-submodules opendssdirect `
  rs_agent\desktop.py
Pop-Location

Write-Host "产物：dist\RestoreAgent\RestoreAgent.exe"
Write-Host "安装包：用 Inno Setup 编译 packaging\setup.iss"
