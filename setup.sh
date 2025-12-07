#!/bin/bash

# Setup script for AML Stack
echo "Setting up AML Stack..."

# Create virtual environment (optional)
if [ "$1" == "--venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
fi

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Initialize database
echo "Initializing database..."
cd data
python database.py
cd ..

# Generate sample data
echo "Generating sample data..."
cd services/generator
python data_generator.py
cd ../..

# Run monitoring engine
echo "Running monitoring engine..."
cd services/monitor
python monitoring_engine.py
cd ../..

echo ""
echo "Setup complete!"
echo ""
echo "To start the web UI, run:"
echo "  cd ui"
echo "  python app.py"
echo ""
echo "Then open http://localhost:5000 in your browser"

