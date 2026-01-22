#!/bin/bash
# PST Backup System - Initialization Script

echo "=========================================="
echo "PST Backup System - Setup"
echo "=========================================="

# Check Python version
python --version

# Create virtual environment
echo "Creating virtual environment..."
python -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/Scripts/activate

# Install requirements
echo "Installing dependencies..."
pip install -r requirements.txt

# Create .env file
echo "Creating .env file..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✓ .env file created (please edit with your configuration)"
else
    echo "✓ .env file already exists"
fi

# Initialize database
echo "Initializing database..."
cd project/server
python -c "from app.database import init_db; init_db()"
cd ../..

echo ""
echo "=========================================="
echo "Setup completed!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Configure SQL Server database"
echo "3. Start the server: python project/server/app/main.py"
echo "4. Start the client: python project/client/backup_agent/agent.py"
echo ""
