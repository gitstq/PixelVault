#!/usr/bin/env python3
"""
PixelVault - Lightweight Local-First Image Encryption Vault
Web server entry point
"""

import sys
import os
import argparse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.web import start_web_server


def main():
    parser = argparse.ArgumentParser(
        description='PixelVault Web UI - Local-First Image Encryption Vault'
    )
    parser.add_argument('--vault', '-v', help='Path to vault directory')
    parser.add_argument('--password', '-p', help='Master password')
    parser.add_argument('--host', default='localhost', help='Host to bind (default: localhost)')
    parser.add_argument('--port', '-P', type=int, default=8420, help='Port to bind (default: 8420)')
    parser.add_argument('--no-browser', action='store_true', help='Do not open browser')

    args = parser.parse_args()

    print("""
╔══════════════════════════════════════════════════╗
║   🔒 PixelVault Web UI                          ║
║   Lightweight Local-First Image Encryption Vault ║
╚══════════════════════════════════════════════════╝
""")

    start_web_server(
        vault_path=args.vault or "",
        password=args.password or "",
        host=args.host,
        port=args.port,
        open_browser=not args.no_browser,
    )


if __name__ == '__main__':
    main()
