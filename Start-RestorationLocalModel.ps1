$ErrorActionPreference = 'Stop'
$port = 8391
if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) { return }

$roots = @(
  $env:RESTORE_LOCAL_LLM_ROOT
  (Join-Path $PSScriptRoot 'var/restoration-llm')
  (Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'deepseek-harness/default-workspace/hc_agent_project/staging/llm')
)
foreach ($runtime in $roots) {
  if (!$runtime) { continue }
  $engine = Join-Path $runtime 'engine/llama-server.exe'
  $model = Join-Path $runtime 'model/Qwen2.5-3B-Instruct-q4_k_m.gguf'
  if ((Test-Path -LiteralPath $engine -PathType Leaf) -and (Test-Path -LiteralPath $model -PathType Leaf)) {
    $logs = Join-Path $PSScriptRoot 'var'
    New-Item -ItemType Directory -Force -Path $logs | Out-Null
    $arguments = @('-m', ('"' + $model + '"'), '-c', '16384', '-t', '8', '--host', '127.0.0.1', '--port', "$port")
    Start-Process -FilePath $engine -ArgumentList $arguments -WorkingDirectory (Split-Path -Parent $engine) -WindowStyle Hidden -RedirectStandardOutput (Join-Path $logs 'llama.log') -RedirectStandardError (Join-Path $logs 'llama.err')
    return
  }
}
