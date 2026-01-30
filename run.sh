#!/bin/bash
# Setup and run script for AI Agent Dashboard

echo "=================================="
echo "AI Agent Dashboard - Setup & Run"
echo "=================================="
echo ""

# Step 1: Create virtual environment
echo "Step 1/5: Creating virtual environment..."
python -m venv venv

# Step 2: Activate virtual environment
echo "Step 2/5: Activating virtual environment..."
if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Step 3: Install dependencies
echo "Step 3/5: Installing dependencies..."
pip install -r requirements.txt

# Step 4: Create logs directory
echo "Step 4/5: Creating logs directory..."
mkdir -p logs

# Step 5: Launch dashboard
echo "Step 5/5: Launching dashboard..."
echo ""
echo "Dashboard will open at http://localhost:8501"
echo "Press Ctrl+C to stop"
echo ""
python src/main.py
