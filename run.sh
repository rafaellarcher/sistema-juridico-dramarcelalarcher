#!/bin/bash
echo "Starting Legal System..."
echo "Installing dependencies..."
pip3 install -r requirements.txt > /dev/null 2>&1

echo "Starting Server on http://localhost:5000"
echo "Press Ctrl+C to stop."
python3 server/app.py
