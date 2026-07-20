[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$RepositoryUrl = "https://github.com/furo-hughes/Website-Path-Checker-PY.git"
$InstallDirectory = Join-Path $env:LOCALAPPDATA "Programs\Website-Path-Checker-PY"
$VirtualEnvironment = Join-Path $InstallDirectory ".venv"

function Write-Status([string]$Message) {
    Write-Host "[Website Path Checker] $Message" -ForegroundColor Cyan
}

function Install-WingetPackage([string]$PackageId) {
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        throw "winget is missing. Install App Installer from the Microsoft Store and run this script again."
    }

    Write-Status "Installing or updating $PackageId"
    & winget install --exact --id $PackageId --accept-package-agreements --accept-source-agreements
    if ($LASTEXITCODE -ne 0) {
        throw "winget could not install $PackageId."
    }
}

function Find-Executable([string]$CommandName, [string]$FallbackPath) {
    $Command = Get-Command $CommandName -ErrorAction SilentlyContinue
    if ($Command) {
        return $Command.Source
    }
    if (Test-Path $FallbackPath) {
        return $FallbackPath
    }
    throw "$CommandName could not be found after installation."
}

if (-not (Get-Command git -ErrorAction SilentlyContinue) -and
    -not (Test-Path "$env:ProgramFiles\Git\cmd\git.exe")) {
    Install-WingetPackage "Git.Git"
}

if (-not (Get-Command py -ErrorAction SilentlyContinue) -and
    -not (Test-Path "$env:SystemRoot\py.exe")) {
    Install-WingetPackage "Python.Python.3.12"
}

$Git = Find-Executable "git" "$env:ProgramFiles\Git\cmd\git.exe"
$PythonLauncher = Find-Executable "py" "$env:SystemRoot\py.exe"

if (Test-Path (Join-Path $InstallDirectory ".git")) {
    Write-Status "Updating existing repository"
    & $Git -C $InstallDirectory pull --ff-only
    if ($LASTEXITCODE -ne 0) {
        throw "Repository update failed. Resolve local Git changes in $InstallDirectory and run this script again."
    }
} elseif (Test-Path $InstallDirectory) {
    throw "The installation directory exists but is not the expected Git repository: $InstallDirectory"
} else {
    New-Item -ItemType Directory -Path (Split-Path -Parent $InstallDirectory) -Force | Out-Null
    Write-Status "Cloning repository"
    & $Git clone $RepositoryUrl $InstallDirectory
    if ($LASTEXITCODE -ne 0) {
        throw "Repository clone failed."
    }
}

if (-not (Test-Path (Join-Path $InstallDirectory "pyproject.toml"))) {
    throw "The repository does not contain pyproject.toml and cannot be installed as this Python project."
}

if (-not (Test-Path (Join-Path $VirtualEnvironment "Scripts\python.exe"))) {
    Write-Status "Creating virtual environment"
    & $PythonLauncher -3 -m venv $VirtualEnvironment
    if ($LASTEXITCODE -ne 0) {
        throw "Virtual environment creation failed."
    }
}

$Python = Join-Path $VirtualEnvironment "Scripts\python.exe"
Write-Status "Installing Python dependencies"
& $Python -m pip install --upgrade pip
& $Python -m pip install --editable $InstallDirectory
if ($LASTEXITCODE -ne 0) {
    throw "Python package installation failed."
}

if (Test-Path (Join-Path $InstallDirectory "tests")) {
    & $Python -m pip install pytest
    & $Python -m pytest
    if ($LASTEXITCODE -ne 0) {
        throw "Tests failed."
    }
}

$Launcher = Join-Path $InstallDirectory "website-path-checker.cmd"
Set-Content -Path $Launcher -Encoding ASCII -Value "@echo off`r`n`"$Python`" -m website_path_checker %*"

Write-Host "Installation completed." -ForegroundColor Green
Write-Host "Program launcher: $Launcher" -ForegroundColor Green
& $Python -m website_path_checker --help
