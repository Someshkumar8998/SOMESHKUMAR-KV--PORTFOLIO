import os
import sys

# Project root-a Python path-la serkkurom, so app.py, config.py ellam import aagum
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import application

# Vercel indha `app` variable-a thaan thedum
app = application