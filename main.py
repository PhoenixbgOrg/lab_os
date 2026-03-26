#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Laboratory OS - Main Entry Point
================================

RitualForge Labs Production Management System

A unified desktop application for managing multiple product families:
- Outdoor repellent tablets
- Liquid perfumes
- Solid perfume sticks
- Scented candles
- Liquid car fresheners
- Solid home fresheners
- Functional rodent deterrent wax cubes

Usage:
    python main.py              # Launch the application
    python -m lab_os            # Alternative launch via package

Requirements:
    - Python 3.8+
    - tkinter (usually included with Python)
    - Pillow (optional, for label generation)
    - qrcode (optional, for QR codes on labels)

Platform Support:
    - Primary: Linux, Windows
    - Secondary: macOS
"""

import sys
import os

# Ensure the lab_os package is in the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_dependencies():
    """Check for optional dependencies and warn if missing."""
    missing = []
    
    try:
        import PIL
    except ImportError:
        missing.append("Pillow (for label generation)")
    
    try:
        import qrcode
    except ImportError:
        missing.append("qrcode (for QR codes)")
    
    if missing:
        print("=" * 60)
        print("WARNING: Optional dependencies missing")
        print("=" * 60)
        for dep in missing:
            print(f"  - {dep}")
        print()
        print("Install with: pip install Pillow qrcode")
        print("=" * 60)
        print()
    
    return len(missing) == 0

def main():
    """Main entry point for Laboratory OS."""
    # Check optional dependencies
    has_all_deps = check_dependencies()
    
    # Import and launch the application
    try:
        from lab_os.gui.app_shell import main as app_main
        app_main()
    except ImportError as e:
        print(f"Error: Could not import application: {e}")
        print()
        print("Make sure you're running from the project root directory.")
        sys.exit(1)
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
