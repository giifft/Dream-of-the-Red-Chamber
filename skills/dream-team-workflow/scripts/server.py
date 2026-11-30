#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp==1.30.0"]
# ///
"""Compatibility entry point for the repository's MCP server."""

from pathlib import Path
from runpy import run_path


if __name__ == "__main__":
    server = Path(__file__).resolve().parents[3] / "mcp_server" / "server.py"
    run_path(str(server), run_name="__main__")
