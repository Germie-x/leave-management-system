"""Backward-compatible SQLite CLI entry point.

The project no longer has a fixed SQLite demo. This module delegates to the
interactive CLI, which is the real application entry point.
"""

from src.frameworks.cli.interactive_cli import main


if __name__ == "__main__":
    main()
