"""Allow running via `python -m noland_capsules_mcp`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
