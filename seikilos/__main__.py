# python -m seikilos ile calismayi saglar.
"""Entry point for python -m seikilos."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
