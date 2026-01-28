"""
Screenshot Viewer & Cleaner - Entry Point
A simple Windows app to browse and delete screenshots.
"""

import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.app import App


def main():
    """Launch the Screenshot Cleaner application."""
    app = App()
    app.run()


if __name__ == "__main__":
    main()
