#!/bin/bash
# B2 (BingeBot) Web App - Startup Script
# Runs the Flask web server

set -e

echo "=================================================="
echo "B2 (BingeBot) - Web App Launcher"
echo "=================================================="
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run: python3 -m venv .venv"
    echo "Then activate it: source .venv/bin/activate"
    echo "And install dependencies: pip install -r requirements.txt"
    exit 1
fi

# Check if TMDB_API_KEY is set
if [ -z "$TMDB_API_KEY" ]; then
    echo "⚠️  Warning: TMDB_API_KEY environment variable is not set"
    echo "Without it, search functionality will not work."
    echo "Set it with: export TMDB_API_KEY='your_api_key'"
    echo ""
fi

# Source virtual environment
source .venv/bin/activate

echo "✓ Virtual environment activated"
echo "✓ Starting B2 Web Server..."
echo ""
echo "🌐 Open your browser to: http://localhost:5000"
echo "📝 Press Ctrl+C to stop the server"
echo ""

# Run the Flask app
python b2_web.py
