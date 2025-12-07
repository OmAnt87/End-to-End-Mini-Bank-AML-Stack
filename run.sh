#!/bin/bash

# Quick start script for AML Stack

echo "Starting AML Case Management UI..."
echo ""
echo "Make sure you have:"
echo "  1. Initialized the database (python data/database.py)"
echo "  2. Generated sample data (python services/generator/data_generator.py)"
echo "  3. Run monitoring (python services/monitor/monitoring_engine.py)"
echo ""
echo "Starting Flask server..."
echo "Open http://localhost:5000 in your browser"
echo ""

cd ui
python app.py

