#!/bin/bash

# RAGScope Startup Script
# This script starts the RAGScope server

echo "🔬 Starting RAGScope..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run: python3.11 -m venv venv"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "Please create .env with your OPENAI_API_KEY"
    echo "See .env.example for reference"
    exit 1
fi

# Check if dependencies are installed
python -c "import langchain" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
fi

echo "✅ Environment ready"
echo ""
echo "🚀 Starting server on http://localhost:8000"
echo "📝 First run will take ~60 seconds to process the PDF"
echo "📝 Subsequent runs will load cached data (~2 seconds)"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the server
python api.py

