param([string]$WorkspaceRoot)

$ErrorActionPreference = 'Stop'
if (-not $WorkspaceRoot) { $WorkspaceRoot = Split-Path -Parent $PSScriptRoot }
$root = (Resolve-Path -LiteralPath $WorkspaceRoot).Path
Push-Location -LiteralPath $root
try {
    foreach ($name in 'node.exe','npm.cmd','ffmpeg.exe','ffprobe.exe','git.exe','codex.cmd','agy.exe') {
        $tool = Get-Command $name -ErrorAction SilentlyContinue
        if ($tool) {
            $flag = if ($name -in 'ffmpeg.exe','ffprobe.exe') { '-version' } else { '--version' }
            "$name $($tool.Source)"
            & $tool.Source $flag | Select-Object -First 1
        } else { "$name AUSENTE" }
    }
    '=== Python ==='
    Get-Command python.exe -All -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source
    if (Get-Command py.exe -ErrorAction SilentlyContinue) { py -0p }
    $pythonRoots = @("$env:LOCALAPPDATA\Programs\Python", "$env:ProgramFiles\Python")
    $candidates = @(Get-Process python -ErrorAction SilentlyContinue | ForEach-Object Path)
    $candidates += @("$root\.venv\Scripts\python.exe")
    $candidates += @(Get-Command python.exe -All -ErrorAction SilentlyContinue | ForEach-Object Source)
    foreach ($dir in $pythonRoots) {
        $candidates += @(Get-ChildItem -LiteralPath $dir -Directory -ErrorAction SilentlyContinue | ForEach-Object { Join-Path $_.FullName python.exe })
    }
    $candidates | Where-Object { $_ -and $_ -notmatch '\\WindowsApps\\' -and (Test-Path -LiteralPath $_ -PathType Leaf) } | Sort-Object -Unique
    '=== Hardware y disco ==='
    if (Get-Command node.exe -ErrorAction SilentlyContinue) {
        node -p "JSON.stringify({cpu:require('os').cpus()[0].model.trim(),logical:require('os').cpus().length,availableParallelism:require('os').availableParallelism(),ram:require('os').totalmem(),freeRam:require('os').freemem()})"
    }
    $drive = [IO.DriveInfo]::new([IO.Path]::GetPathRoot($root))
    [pscustomobject]@{drive=$drive.Name; fileSystem=$drive.DriveFormat; freeBytes=$drive.AvailableFreeSpace; totalBytes=$drive.TotalSize} | ConvertTo-Json -Compress
    try {
        Get-CimInstance Win32_VideoController -OperationTimeoutSec 3 | Select-Object Name,DriverVersion | ConvertTo-Json -Compress
    } catch {
        "Win32_VideoController: $($_.Exception.Message)"
        $displayClass = 'HKLM:\SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}'
        foreach ($index in 0..15) {
            $key = Join-Path $displayClass ('{0:D4}' -f $index)
            $adapter = Get-ItemProperty -LiteralPath $key -ErrorAction SilentlyContinue
            if ($adapter.DriverDesc) {
                [pscustomobject]@{gpu=$adapter.DriverDesc; driver=$adapter.DriverVersion; vramBytes=$adapter.'HardwareInformation.qwMemorySize'} | ConvertTo-Json -Compress
            }
        }
    }
    '=== IDE y manifiestos de extensiones ==='
    $ide = Get-Process -Name 'Antigravity IDE' -ErrorAction SilentlyContinue | Where-Object Path | Select-Object -First 1
    if ($ide) { Get-Item -LiteralPath $ide.Path | ForEach-Object { "$($_.FullName) $($_.VersionInfo.ProductVersion)" } }
    foreach ($profilePath in @('.antigravity-ide','.antigravity','.vscode')) {
        $manifest = Join-Path $env:USERPROFILE "$profilePath\extensions\extensions.json"
        if (Test-Path -LiteralPath $manifest -PathType Leaf) {
            $items = Get-Content -LiteralPath $manifest -Raw -Encoding UTF8 | ConvertFrom-Json
            $matches = @($items | Where-Object { $_.identifier.id -eq 'openai.chatgpt' })
            "$manifest Codex=$($matches.Count)"
            $matches | ForEach-Object { "$($_.identifier.id) $($_.version) $($_.relativeLocation)" }
        }
    }
    '=== Configuraciones MCP (solo presencia) ==='
    $paths = @("$root\.agents\mcp_config.json", "$root\.agents\plugins", "$root\.codex\config.toml",
        "$env:USERPROFILE\.gemini\config\mcp_config.json", "$env:USERPROFILE\.gemini\antigravity-ide\mcp_config.json",
        "$env:USERPROFILE\.gemini\antigravity\mcp_config.json", "$env:USERPROFILE\.codex\config.toml")
    if ($env:CODEX_HOME) { $paths += Join-Path $env:CODEX_HOME 'config.toml' }
    $paths | Sort-Object -Unique | ForEach-Object { "$(Test-Path -LiteralPath $_) $_" }
    "Skills compartidas en disco: $(@(Get-ChildItem -LiteralPath "$root\.agents\skills" -Directory -ErrorAction SilentlyContinue | Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName SKILL.md) }).Count)"
    foreach ($package in 'remotion','hyperframes') {
        "$package en node_modules del workspace: $(Test-Path -LiteralPath "$root\node_modules\$package\package.json")"
    }
    if (Get-Command git.exe -ErrorAction SilentlyContinue) { git rev-parse --show-toplevel }
} finally { Pop-Location }
