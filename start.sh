#!/bin/bash
# Replit startup script for HAI Warning System
cd hai_warning_system
echo "Training models..."
python train_and_setup.py
echo "Starting Flask server..."
python backend/app.py
