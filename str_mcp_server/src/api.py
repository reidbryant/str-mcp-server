"""FastAPI application for the STR MCP Server."""

import secrets
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.sessions import SessionMiddleware

from str_mcp_server.src.mcp import STRMCPServer
from str_mcp_server.src.settings import settings
from str_mcp_server.utils.pylogger import get_python_logger

logger = get_python_logger(settings.PYTHON_LOG_LEVEL)

server = STRMCPServer()

if settings.MCP_TRANSPORT_PROTOCOL == "sse":
    from fastmcp.server.http import create_sse_app

    mcp_app = create_sse_app(server.mcp, message_path="/sse/message", sse_path="/sse")
else:
    mcp_app = server.mcp.http_app(path="/mcp")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    async with mcp_app.lifespan(app):
        logger.info("STR MCP Server ready to accept connections")
        yield


app = FastAPI(lifespan=lifespan, title="STR MCP Server", version="0.1.0")


def _get_session_secret() -> str:
    if settings.SESSION_SECRET:
        return settings.SESSION_SECRET
    return secrets.token_urlsafe(32)


app.add_middleware(
    SessionMiddleware,
    secret_key=_get_session_secret(),
    session_cookie="str_mcp_session",
    max_age=60 * 60 * 24,
    same_site="lax",
    https_only=False,
)

if settings.CORS_ENABLED:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=settings.CORS_CREDENTIALS,
        allow_methods=settings.CORS_METHODS,
        allow_headers=settings.CORS_HEADERS,
    )


@app.get("/health")
async def health_check():
    return JSONResponse(
        status_code=200,
        content={
            "status": "healthy",
            "service": "str-mcp-server",
            "transport_protocol": settings.MCP_TRANSPORT_PROTOCOL,
            "version": "0.1.0",
            "tools": ["search_zillow", "calc_return", "cap_rate"],
        },
    )


app.mount("/", mcp_app)
