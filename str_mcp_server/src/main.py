"""Main entry point for the STR MCP Server."""

import sys
from typing import Any

import uvicorn

from str_mcp_server.src.api import app
from str_mcp_server.src.settings import settings, validate_config
from str_mcp_server.utils.pylogger import get_python_logger, get_uvicorn_log_config

logger = get_python_logger()


def main() -> None:
    """Start the STR MCP Server."""
    try:
        validate_config(settings)
        logger.info(f"Starting STR MCP Server on {settings.MCP_HOST}:{settings.MCP_PORT}")
        logger.info(f"Transport protocol: {settings.MCP_TRANSPORT_PROTOCOL}")

        uvicorn_config: dict[str, Any] = {}
        if settings.MCP_SSL_KEYFILE and settings.MCP_SSL_CERTFILE:
            uvicorn_config["ssl_keyfile"] = settings.MCP_SSL_KEYFILE
            uvicorn_config["ssl_certfile"] = settings.MCP_SSL_CERTFILE

        uvicorn.run(
            app,
            host=settings.MCP_HOST,
            port=settings.MCP_PORT,
            log_config=get_uvicorn_log_config(settings.PYTHON_LOG_LEVEL),
            **uvicorn_config,
        )
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.critical(f"Server startup failed: {e}", exc_info=True)
        sys.exit(1)
    finally:
        logger.info("STR MCP Server shutting down")


if __name__ == "__main__":
    main()
