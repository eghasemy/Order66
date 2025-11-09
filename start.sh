#!/bin/bash

# Startup script for methylong-gui

echo "Starting nf-core/methylong Web GUI..."
echo "========================================"
echo ""

# Check for Python
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

# Check for Nextflow
if ! command -v nextflow &> /dev/null; then
    echo "Warning: Nextflow is not installed or not in PATH"
    echo "Please install Nextflow: https://www.nextflow.io/docs/latest/getstarted.html"
    echo ""
fi

# Check if requirements are installed
if ! python3 -c "import flask" 2>/dev/null; then
    echo "Installing Python dependencies..."
    pip3 install -r requirements.txt
fi

# Create necessary directories
mkdir -p uploads results

echo ""
echo "Starting Flask server..."
echo "Access the GUI at: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the application
python3 app.py
