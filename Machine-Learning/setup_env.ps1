# ============================================
# DRL Network IDS - Automated Setup Script
# ============================================
# This script automates the virtual environment setup
# and dependency installation for the project.

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  DRL Network IDS - Setup Script" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Check Python installation
Write-Host "[1/5] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "   ✓ Found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "   ✗ ERROR: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "   Please install Python 3.8+ from https://www.python.org/" -ForegroundColor Red
    exit 1
}

# Check if virtual environment already exists
Write-Host "`n[2/5] Checking virtual environment..." -ForegroundColor Yellow
if (Test-Path ".\venv") {
    Write-Host "   ! Virtual environment already exists" -ForegroundColor Yellow
    $response = Read-Host "   Do you want to recreate it? (y/N)"
    if ($response -eq 'y' -or $response -eq 'Y') {
        Write-Host "   Removing existing virtual environment..." -ForegroundColor Yellow
        Remove-Item -Recurse -Force ".\venv"
    } else {
        Write-Host "   Skipping virtual environment creation" -ForegroundColor Cyan
        $skipVenv = $true
    }
}

# Create virtual environment
if (-not $skipVenv) {
    Write-Host "   Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    if ($LASTEXITCODE -eq 0) {
        Write-Host "   ✓ Virtual environment created successfully" -ForegroundColor Green
    } else {
        Write-Host "   ✗ ERROR: Failed to create virtual environment" -ForegroundColor Red
        exit 1
    }
}

# Activate virtual environment
Write-Host "`n[3/5] Activating virtual environment..." -ForegroundColor Yellow
$activateScript = ".\venv\Scripts\Activate.ps1"

# Check execution policy
$executionPolicy = Get-ExecutionPolicy -Scope CurrentUser
if ($executionPolicy -eq "Restricted" -or $executionPolicy -eq "Undefined") {
    Write-Host "   ! Execution policy is restrictive: $executionPolicy" -ForegroundColor Yellow
    Write-Host "   Updating execution policy for current user..." -ForegroundColor Yellow
    try {
        Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
        Write-Host "   ✓ Execution policy updated" -ForegroundColor Green
    } catch {
        Write-Host "   ✗ ERROR: Failed to update execution policy" -ForegroundColor Red
        Write-Host "   Please run: Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser" -ForegroundColor Red
        exit 1
    }
}

# Activate the virtual environment
try {
    & $activateScript
    Write-Host "   ✓ Virtual environment activated" -ForegroundColor Green
} catch {
    Write-Host "   ✗ ERROR: Failed to activate virtual environment" -ForegroundColor Red
    exit 1
}

# Upgrade pip
Write-Host "`n[4/5] Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip --quiet
if ($LASTEXITCODE -eq 0) {
    Write-Host "   ✓ pip upgraded successfully" -ForegroundColor Green
} else {
    Write-Host "   ! Warning: pip upgrade failed (continuing anyway)" -ForegroundColor Yellow
}

# Install dependencies
Write-Host "`n[5/5] Installing dependencies from requirements.txt..." -ForegroundColor Yellow
Write-Host "   This may take several minutes..." -ForegroundColor Cyan

pip install -r requirements.txt

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n   ✓ All dependencies installed successfully!" -ForegroundColor Green
} else {
    Write-Host "`n   ✗ ERROR: Some dependencies failed to install" -ForegroundColor Red
    Write-Host "   Please check the error messages above" -ForegroundColor Red
    exit 1
}

# Verify key packages
Write-Host "`n[*] Verifying key packages..." -ForegroundColor Yellow
$packages = @("numpy", "pandas", "elasticsearch", "stable-baselines3", "gym", "shap")
$allInstalled = $true

foreach ($package in $packages) {
    try {
        python -c "import $package" 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "   ✓ $package" -ForegroundColor Green
        } else {
            Write-Host "   ✗ $package" -ForegroundColor Red
            $allInstalled = $false
        }
    } catch {
        Write-Host "   ✗ $package" -ForegroundColor Red
        $allInstalled = $false
    }
}

# Final summary
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "          Setup Complete!" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

if ($allInstalled) {
    Write-Host "✓ Environment is ready to use`n" -ForegroundColor Green
    
    Write-Host "Next Steps:" -ForegroundColor Yellow
    Write-Host "1. Ensure Elasticsearch is running on localhost:9200" -ForegroundColor White
    Write-Host "2. Place the trained model at: ..\phase8_drl_model.zip" -ForegroundColor White
    Write-Host "3. Place the dataset at: ..\CIC_IDS2017.csv" -ForegroundColor White
    Write-Host "`n4. Run the synthetic streamer:" -ForegroundColor White
    Write-Host "   python synthetic_streamer.py`n" -ForegroundColor Cyan
    Write-Host "5. Run the DRL agent (in a new terminal):" -ForegroundColor White
    Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Cyan
    Write-Host "   python DRL_agent.py`n" -ForegroundColor Cyan
    
    Write-Host "For production use with Packetbeat:" -ForegroundColor Yellow
    Write-Host "   python aggregator.py`n" -ForegroundColor Cyan
    
    Write-Host "For C2 Beacon Detection (FFT Analysis):" -ForegroundColor Yellow
    Write-Host "   python fft_c2_detector.py`n" -ForegroundColor Cyan
    
    Write-Host "See README.md for detailed documentation`n" -ForegroundColor White
} else {
    Write-Host "! Some packages failed verification" -ForegroundColor Yellow
    Write-Host "  You may need to reinstall dependencies manually`n" -ForegroundColor Yellow
}

Write-Host "========================================`n" -ForegroundColor Cyan
