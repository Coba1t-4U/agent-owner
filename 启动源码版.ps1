# 新型配电系统恢复智能体 · 源码版启动器
$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
& (Join-Path $root 'Initialize-RestorationProfile.ps1')
& (Join-Path $root '启动恢复面板.ps1')
try { & (Join-Path $root 'Start-RestorationLocalModel.ps1') } catch { Write-Warning $_.Exception.Message }
$env:DSH_HOME = Join-Path $root 'var/dsh-home'
$env:Path = 'C:\Program Files\nodejs;' + $env:Path
$varDir = Join-Path $root 'var'
New-Item -ItemType Directory -Force $varDir | Out-Null
$urlFile = Join-Path $varDir 'last-url.txt'
$log = Join-Path $varDir 'server.log'
$err = Join-Path $varDir 'server.err'


function Open-AppWindow([string]$u) {
  $desktop = Join-Path $root 'var/desktop-runtime/electron.exe'
  if ((Test-Path -LiteralPath $desktop -PathType Leaf) -and $u.Contains('?token=')) {
    Start-Process -FilePath $desktop -ArgumentList @('--restore-workbench') -WorkingDirectory $root
    return
  }
  $edges = @('C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe', 'C:\Program Files\Microsoft\Edge\Application\msedge.exe')
  $edge = $edges | Where-Object { Test-Path $_ } | Select-Object -First 1
  if ($edge) {
    Start-Process -FilePath $edge -ArgumentList @("--app=$u", '--window-size=1440,920', "--user-data-dir=$env:TEMP\rs-app-edge", '--no-first-run', '--no-default-browser-check')
  } else {
    Start-Process $u
  }
}
function Test-Alive([string]$u) {
  try { $r = Invoke-WebRequest -UseBasicParsing -Uri $u -TimeoutSec 3; return $r.StatusCode -eq 200 } catch { return $false }
}

if (Test-Path $urlFile) {
  $u = (Get-Content $urlFile -Raw).Trim()
  if ($u -and (Test-Alive $u)) { Open-AppWindow $u; exit 0 }
}

function Test-Free([int]$p) {
  $c = New-Object System.Net.Sockets.TcpClient
  try { $c.Connect('127.0.0.1', $p); $c.Close(); return $false } catch { return $true }
}
$port = 0
foreach ($p in 8911..8925) { if (Test-Free $p) { $port = $p; break } }
if ($port -eq 0) { $port = 8911 }

$node = (Get-Command node.exe -ErrorAction Stop).Source
Remove-Item $log -ErrorAction SilentlyContinue
$nodeArgs = @('apps\cli\lib\bin.js', '--profile', 'web', '--no-open', '--port', "$port")
$proc = Start-Process -FilePath $node -ArgumentList $nodeArgs -WorkingDirectory $root -RedirectStandardOutput $log -RedirectStandardError $err -PassThru -WindowStyle Hidden

$url = $null
for ($i = 0; $i -lt 120; $i++) {
  Start-Sleep -Milliseconds 500
  if (Test-Path $log) {
    $m = Select-String -Path $log -Pattern 'http://127\.0\.0\.1:\d+/\?token=[\w\-]+' -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($m) { $url = $m.Matches[0].Value; break }
  }
  if ($proc.HasExited) { break }
}

if ($url) {
  Set-Content -Path $urlFile -Value $url -Encoding ascii
  Open-AppWindow $url
} else {
  Open-AppWindow "http://127.0.0.1:$port/"
}
