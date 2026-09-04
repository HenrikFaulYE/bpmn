[CmdletBinding()]
param(
    [ValidateSet('logistics', 'banking', 'pharma', 'starship')]
    [string]$Domain = 'logistics',
    [int]$Seed = 20260904,
    [string]$Output
)

Set-StrictMode -Version Latest
$projectRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
if ([string]::IsNullOrWhiteSpace($Output)) {
    $Output = Join-Path $projectRoot ".runtime\demo-generated-$Domain-$Seed"
}
$outputPath = [System.IO.Path]::GetFullPath($Output)

# Fail closed on a non-empty destination.  Mixing an earlier dataset or a
# source file into a new public pack would make the manifest/privacy gate
# ambiguous, so the user must choose a fresh destination explicitly.
if (Test-Path -LiteralPath $outputPath) {
    $existing = Get-ChildItem -LiteralPath $outputPath -Force -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($null -ne $existing) {
        throw "Output directory is not empty: $outputPath. Choose a fresh --Output path."
    }
}

$python = $null
if (-not [string]::IsNullOrWhiteSpace($env:BPMN_DEMO_PYTHON) -and (Test-Path -LiteralPath $env:BPMN_DEMO_PYTHON)) {
    $python = $env:BPMN_DEMO_PYTHON
}
if ($null -eq $python) {
    $bundled = Join-Path $env:USERPROFILE '.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
    if (Test-Path -LiteralPath $bundled) { $python = $bundled }
}
if ($null -eq $python) {
    $pythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if ($null -ne $pythonCommand) { $python = $pythonCommand.Source }
}
if ($null -eq $python) {
    throw 'No Python interpreter found. Install Python 3 or set BPMN_DEMO_PYTHON to python.exe.'
}

Push-Location $projectRoot
try {
    & $python -m demo_generator all --domain $Domain --output $outputPath --seed $Seed
    if ($LASTEXITCODE -ne 0) {
        throw "Synthetic demo generation failed with exit code $LASTEXITCODE. Read SECURITY_REPORT.md only after a PASS result."
    }
    Write-Host "Synthetic demo pack created and validated: $outputPath"
}
finally {
    Pop-Location
}
