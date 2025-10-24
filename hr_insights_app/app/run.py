#!/usr/bin/env python3
"""
HR Insights Dashboard Launcher
This script launches the Streamlit app without showing a separate page in the sidebar.
"""

import subprocess
import sys
import os

def main():
    # Get the directory where this script is located
    app_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Change to the app directory
    os.chdir(app_dir)
    
    # Run streamlit with the main app
    subprocess.run([sys.executable, "-m", "streamlit", "run", "main.py"])

if __name__ == "__main__":
    main()
