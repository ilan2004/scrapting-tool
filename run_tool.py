"""
Simple wrapper to run the Business Age Detection tool.
Usage: python run_tool.py input.csv output.csv
"""

import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Now import and run the CLI
from src.cli import main

if __name__ == '__main__':
    sys.exit(main())
