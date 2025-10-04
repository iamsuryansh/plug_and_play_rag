#!/bin/bash

# Quick start script for the RAG system

echo "🚀 Starting Plug-and-Play RAG System"
echo "=================================="

# Check if .env file exists
if [ ! -f .env ]; then
    echo "📋 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your API keys before running!"
    echo "   Required: GEMINI_API_KEY or OPENAI_API_KEY"
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed"
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is required but not installed"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "🐍 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Create data directory
mkdir -p data/chroma_db

# Create data directories
mkdir -p data/chroma_db documents

# Start the application
echo "🏃 Starting FastAPI server..."
echo "📖 API documentation will be available at: http://localhost:8000/docs"
echo "🧪 Run './test.sh' in another terminal to test the system"
echo ""

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload