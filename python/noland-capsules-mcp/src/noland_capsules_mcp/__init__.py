"""Local stdio MCP bridge, freshness-aware disk cache, and ZIP verifier for Noland Context Capsules."""

__version__ = "0.1.1"

DEFAULT_ENDPOINT = "https://capsules.nolandsoftwarellc.com/mcp"
READONLY_ENDPOINT = "https://capsules.nolandsoftwarellc.com/mcp/readonly"
SUPPORTED_PROTOCOLS = ("2025-06-18", "2025-03-26", "2024-11-05")
SERVER_NAME = "noland-capsules-mcp"
