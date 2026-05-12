#!/bin/bash
# Quick deployment script for Railway
# Usage: bash deploy.sh

set -e

echo "🚀 Real Estate Recommendation System — Railway Deployment"
echo "============================================================"
echo ""

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt
echo "✓ Dependencies installed"

# Train the model
echo ""
echo "Training the model (this may take 1-2 minutes)..."
python3 train_model.py
echo "✓ Model trained and saved"

# Test locally
echo ""
echo "Starting local server (Ctrl+C to stop)..."
echo "Test at: http://localhost:5000/health"
echo ""

python3 app.py
