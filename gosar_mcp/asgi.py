"""ASGI entrypoint for running under `uvicorn --reload` during development.

`mcp.run()` (used by main.py) blocks and owns its own uvicorn instance, which
can't be handed to uvicorn's `--reload` process manager. `--reload` instead
needs an import string (module:app) it can re-import in a fresh worker on
every change, so we expose the app object here instead.
"""

from gosar_mcp.config import settings
from gosar_mcp.server import mcp

app = mcp.http_app(allowed_hosts=[settings.public_host] if settings.public_host else None)
