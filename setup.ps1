# Setup Script for Windows
# Run this script to set up the project

Write-Host "==============================================================" -ForegroundColor Cyan
Write-Host "Bill Data Extraction API - Setup Script" -ForegroundColor Cyan
Write-Host "==============================================================" -ForegroundColor Cyan
Write-Host ""

# Check Python version
Write-Host "Checking Python version..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Python not found. Please install Python 3.9+ from https://www.python.org" -ForegroundColor Red
    exit 1
}

# Check if virtual environment exists
Write-Host ""
Write-Host "Setting up virtual environment..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "✓ Virtual environment already exists" -ForegroundColor Green
} else {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "✓ Virtual environment created" -ForegroundColor Green
}

# Activate virtual environment
Write-Host ""
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# Install dependencies
Write-Host ""
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install --upgrade pip
pip install -r requirements.txt

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Dependencies installed successfully" -ForegroundColor Green
} else {
    Write-Host "✗ Failed to install dependencies" -ForegroundColor Red
    exit 1
}

# Check for .env file
Write-Host ""
Write-Host "Checking environment configuration..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host "✓ .env file exists" -ForegroundColor Green
} else {
    Write-Host "! .env file not found. Creating from template..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "✓ .env file created from template" -ForegroundColor Green
    Write-Host ""
    Write-Host "⚠ IMPORTANT: Edit .env file and add your Google API key!" -ForegroundColor Red
    Write-Host "   Get your API key from: https://makersuite.google.com/app/apikey" -ForegroundColor Yellow
}

# Check Poppler installation (optional for Windows)
Write-Host ""
Write-Host "Checking Poppler installation (for PDF processing)..." -ForegroundColor Yellow
$popplerCheck = Get-Command pdfinfo -ErrorAction SilentlyContinue
if ($popplerCheck) {
    Write-Host "✓ Poppler is installed" -ForegroundColor Green
} else {
    Write-Host "! Poppler not found (required for PDF processing)" -ForegroundColor Yellow
    Write-Host "  Install via: choco install poppler" -ForegroundColor Yellow
    Write-Host "  Or download from: https://github.com/oschwartz10612/poppler-windows/releases/" -ForegroundColor Yellow
}

# Final message
Write-Host ""
Write-Host "==============================================================" -ForegroundColor Cyan
Write-Host "Setup completed!" -ForegroundColor Green
Write-Host "==============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Edit .env file and add your GOOGLE_API_KEY" -ForegroundColor White
Write-Host "2. Run the API: python app.py" -ForegroundColor White
Write-Host "3. Test the API: python test_api.py" -ForegroundColor White
Write-Host "4. Visit http://localhost:8000 in your browser" -ForegroundColor White
Write-Host ""
Write-Host "For deployment instructions, see DEPLOYMENT.md" -ForegroundColor Cyan
Write-Host ""
