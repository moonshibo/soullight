param([string]$Python)

$ErrorActionPreference = 'Stop'
$project = Split-Path $PSScriptRoot
if (-not $Python) {
    $Python = Join-Path $project '.venv\Scripts\python.exe'
}
$runtime = & $Python -c "import sys; print(sys.base_prefix)"
if ($LASTEXITCODE -ne 0) { throw 'Could not locate Python.' }
$pygame = & $Python -c "import importlib.util; print(importlib.util.find_spec('pygame').submodule_search_locations[0])"
if ($LASTEXITCODE -ne 0) { throw 'Install pygame-ce in the build environment first.' }
$stage = Join-Path ([IO.Path]::GetTempPath()) ('SoulLight-build-' + [guid]::NewGuid())
$payload = Join-Path $stage 'payload'
New-Item -ItemType Directory -Path $payload, "$payload\source", "$payload\site-packages" | Out-Null
try {
    foreach ($name in @('pythonw.exe', 'python312.dll', 'python3.dll', 'vcruntime140.dll', 'vcruntime140_1.dll', 'LICENSE.txt')) {
        Copy-Item -LiteralPath (Join-Path $runtime $name) -Destination $payload
    }
    foreach ($name in @('Lib', 'DLLs')) {
        & robocopy (Join-Path $runtime $name) (Join-Path $payload $name) /E /XD site-packages test tests __pycache__ /NFL /NDL /NJH /NJS /NP | Out-Null
        if ($LASTEXITCODE -ge 8) { throw "Could not copy Python $name." }
    }
    & robocopy $pygame "$payload\site-packages\pygame" /E /XD tests __pycache__ /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw 'Could not copy Pygame CE.' }
    Set-Content -LiteralPath "$payload\python312._pth" -Value @('Lib', 'DLLs', 'site-packages', 'source') -Encoding ASCII
    Copy-Item -LiteralPath "$PSScriptRoot\main.py", "$PSScriptRoot\audio.py", "$PSScriptRoot\lumi.py", "$PSScriptRoot\journey.py" -Destination "$payload\source"
    Copy-Item -LiteralPath "$PSScriptRoot\assets" -Destination "$payload\source" -Recurse
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $archive = Join-Path $stage 'payload.zip'
    [IO.Compression.ZipFile]::CreateFromDirectory($payload, $archive)
    $exe = Join-Path $project 'game\SoulLight.exe'
    $compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
    & $compiler /nologo /target:winexe /platform:x64 "/out:$exe" "/resource:$archive,SoulLightPayload" /r:System.Windows.Forms.dll /r:System.IO.Compression.dll /r:System.IO.Compression.FileSystem.dll "$PSScriptRoot\windows_launcher.cs"
    if ($LASTEXITCODE -ne 0) { throw 'Windows launcher compilation failed.' }
} finally {
    if ((Split-Path $stage) -eq [IO.Path]::GetTempPath().TrimEnd('\') -and (Split-Path $stage -Leaf) -like 'SoulLight-build-*') {
        Remove-Item -LiteralPath $stage -Recurse -Force
    }
}
