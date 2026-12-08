$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$port = 8811
function Test-RestorePanel {
  try {
    $response = Invoke-WebRequest -UseBasicParsing -Uri "http://127.0.0.1:$port/health" -TimeoutSec 1
    return $response.Content -eq 'restore-workbench'
  } catch { return $false }
}
if (Test-RestorePanel) { return }
$python = Join-Path $root 'var/restoration-engine/Scripts/python.exe'
if (!(Test-Path -LiteralPath $python -PathType Leaf)) {
  $python = Join-Path ([Environment]::GetFolderPath('UserProfile')) '.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe'
}
if (!(Test-Path -LiteralPath $python -PathType Leaf)) {
  $python = (Get-Command python.exe -ErrorAction Stop).Source
}
$script = Join-Path $root 'integrations/restore-agent/webapp.py'
$logs = Join-Path $root 'var'
New-Item -ItemType Directory -Force -Path $logs | Out-Null
$process = Start-Process -FilePath $python -ArgumentList @("-B", ('"' + $script + '"'), '--port', "$port") -WorkingDirectory $root -WindowStyle Hidden -PassThru
for ($attempt = 0; $attempt -lt 25; $attempt++) {
  if (Test-RestorePanel) { return }
  if ($process.HasExited) { break }
  Start-Sleep -Milliseconds 200
}
throw '恢复分析资料服务启动失败，请检查本地端口 8811。'
