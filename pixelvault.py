#!/usr/bin/env python3
"""
PixelVault - Lightweight Local-First Image Encryption Vault
Entry point for CLI and TUI modes
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from tui import main

if __name__ == '__main__':
    main()
