#!/bin/bash

echo "================================================"
echo "  Postlight - Modern API Testing Tool"
echo "================================================"
echo

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "Python3 is not installed!"
    echo "Please install Python 3.8+ from https://python.org"
    exit 1
fi

# Check if Node.js is available
if ! command -v node &> /dev/null; then
    echo "Node.js is not installed!"
    echo "Please install Node.js 18+ from https://nodejs.org"
    exit 1
fi

# Install Python dependencies if needed
echo "Checking Python dependencies..."
if ! pip show fastapi &> /dev/null; then
    echo "Installing Python dependencies..."
    pip install -r postlight/backend/requirements.txt
fi

# Install Node dependencies if needed
if [ ! -d "postlight/frontend/node_modules" ]; then
    echo "Installing frontend dependencies..."
    cd postlight/frontend
    npm install
    cd ../..
fi

echo
echo "Starting Postlight..."
python3 start.py
