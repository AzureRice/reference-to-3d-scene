param(
    [string]$Out = "SceneLauncher.exe",
    [string]$Icon = ""
)

# Build the zero-dependency Windows launcher with the .NET Framework 4.x csc.exe.
# ASCII-only script so Windows PowerShell 5.1 reads it correctly without a BOM.
$ErrorActionPreference = "Stop"

$csc = Join-Path $env:WINDIR "Microsoft.NET\Framework64\v4.0.30319\csc.exe"
if (-not (Test-Path $csc)) {
    $csc = Join-Path $env:WINDIR "Microsoft.NET\Framework\v4.0.30319\csc.exe"
}
if (-not (Test-Path $csc)) { throw "csc.exe (.NET Framework 4.x) not found." }

$src = Join-Path $PSScriptRoot "Launcher.cs"
if (-not (Test-Path $src)) { throw "Launcher.cs not found next to build.ps1." }
$outFull = [IO.Path]::GetFullPath((Join-Path (Get-Location) $Out))
if (-not $Icon) {
    $maybe = Join-Path $PSScriptRoot "icon.ico"
    if (Test-Path $maybe) { $Icon = $maybe }
}

$compilerArgs = @("/nologo", "/codepage:65001", "/target:winexe", "/optimize+", "/out:$outFull",
                  "/r:System.Windows.Forms.dll", "/r:System.Drawing.dll")
if ($Icon) { $compilerArgs += "/win32icon:$([IO.Path]::GetFullPath($Icon))" }
$compilerArgs += $src

& $csc @compilerArgs
if ($LASTEXITCODE -ne 0) { throw "Build failed (exit $LASTEXITCODE)." }
Write-Host "Built $outFull"
Write-Host "Place launcher.conf (copy launcher.conf.example) and optional icon.ico next to the exe."
