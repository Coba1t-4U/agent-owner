$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$env:DSH_HOME = Join-Path $root 'var/dsh-home'
$profile = Join-Path $env:DSH_HOME 'profiles/web'
$templates = Join-Path $root 'integrations/restore-agent/profile'
$patch = Join-Path $profile 'cordis.patch.yml'
New-Item -ItemType Directory -Path $profile -Force | Out-Null
foreach ($name in @('cordis.yml', 'package.json', 'pnpm-workspace.yaml')) {
  $destination = Join-Path $profile $name
  if (!(Test-Path -LiteralPath $destination)) {
    Copy-Item -LiteralPath (Join-Path $templates $name) -Destination $destination
  }
}
$python = Join-Path $root 'var/restoration-engine/Scripts/python.exe'
if (!(Test-Path -LiteralPath $python -PathType Leaf)) {
  throw '请先按 README 设置恢复计算用的 Python 环境。'
}
if (!(Test-Path -LiteralPath $patch)) {
  $mcp = Join-Path $root 'integrations/restore-agent/mcp_server.py'
  $plugin = [uri]::new((Join-Path $root 'integrations/restore-agent/domain-tools.mjs'))
  $contents = [IO.File]::ReadAllText((Join-Path $templates 'cordis.patch.yml.template'))
  $contents = $contents.Replace('__RESTORE_PYTHON__', (ConvertTo-Json -InputObject $python -Compress))
  $contents = $contents.Replace('__RESTORE_MCP__', (ConvertTo-Json -InputObject $mcp -Compress))
  $contents = $contents.Replace('__RESTORE_PLUGIN__', (ConvertTo-Json -InputObject $plugin.AbsoluteUri -Compress))
  [IO.File]::WriteAllText($patch, $contents, [Text.UTF8Encoding]::new($false))
}
$database = Join-Path $root '知识库/kb.sqlite'
$readings = Join-Path $root '知识库/文献'
if (!(Test-Path -LiteralPath $database) -and (Test-Path -LiteralPath $readings)) {
  & $python -B -X utf8 (Join-Path $root 'tools/kb.py') add $readings | Out-Null
  if ($LASTEXITCODE) { throw '初始化公开知识索引失败。' }
}
