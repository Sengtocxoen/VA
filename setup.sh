#!/bin/bash
# VA Setup Script

echo "========================================"
echo "VA - Vulnerability Assessment Setup"
echo "========================================"

# Create virtual environment
echo "Creating Python virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r backend/requirements.txt

# Create necessary directories
echo "Creating directories..."
mkdir -p reports
mkdir -p backend

# Copy environment file
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
fi

# Make CLI executable
echo "Making CLI executable..."
chmod +x va-cli.py

# Create symlink for easy access
echo "Creating va-cli command..."
if [ ! -L venv/bin/va-cli ]; then
    ln -s "$(pwd)/va-cli.py" venv/bin/va-cli
fi

echo ""
echo "========================================"
echo "✓ Setup complete!"
echo "========================================"
echo ""
echo "Quick Start:"
echo "  1. Activate the virtual environment:"
echo "     source venv/bin/activate"
echo ""
echo "  2. Initialize with sample data:"
echo "     ./va-cli.py init"
echo ""
echo "  3. Try these commands:"
echo "     ./va-cli.py status"
echo "     ./va-cli.py checklist list"
echo "     ./va-cli.py vuln list"
echo "     ./va-cli.py report dashboard"
echo ""
echo "  4. Start the API server (optional):"
echo "     python backend/api.py"
echo "     API will be available at http://localhost:8000"
echo ""
