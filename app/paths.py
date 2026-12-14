import os
import sys


def resource_path(*parts):
    """Return absolute path to a bundled resource (works in dev and PyInstaller)."""
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return os.path.join(base, *parts)
    # Project root: parent of the app package directory
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, *parts)
