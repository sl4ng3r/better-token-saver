#!/usr/bin/env python3
"""Run the installed plugin helper without pip installation."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bts.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
