#!/bin/bash
# Setup Script for Linux/Mac
# Run this script to set up the project

echo "=============================================================="
echo "Bill Data Extraction API - Setup Script"
echo "=============================================================="
echo ""

# Check Python version
echo "Checking Python version..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✓ Python found: $PYTHON_VERSION"
else
    echo "✗ Python not found. Please install Python 3.9+"
    exit 1
fi

# Check if virtual environment exists
echo ""
echo "Setting up virtual environment..."
if [ -d "venv" ]; then
    echo "✓ Virtual environment already exists"
else
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed successfully"
else
    echo "✗ Failed to install dependencies"
    exit 1
fi

# Check for .env file
echo ""
echo "Checking environment configuration..."
if [ -f ".env" ]; then
    echo "✓ .env file exists"
else
    echo "! .env file not found. Creating from template..."
    cp .env.example .env
    echo "✓ .env file created from template"
    echo ""
    echo "⚠ IMPORTANT: Edit .env file and add your Google API key!"
    echo "   Get your API key from: https://makersuite.google.com/app/apikey"
fi

# Check Poppler installation
echo ""
echo "Checking Poppler installation (for PDF processing)..."
if command -v pdfinfo &> /dev/null; then
    echo "✓ Poppler is installed"
else
    echo "! Poppler not found (required for PDF processing)"
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo "  Install via: sudo apt-get install poppler-utils"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "  Install via: brew install poppler"
    fi
fi

# Final message
echo ""
echo "=============================================================="
echo "Setup completed!"
echo "=============================================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your GOOGLE_API_KEY"
echo "2. Run the API: python app.py"
echo "3. Test the API: python test_api.py"
echo "4. Visit http://localhost:8000 in your browser"
echo ""
echo "For deployment instructions, see DEPLOYMENT.md"
echo ""
