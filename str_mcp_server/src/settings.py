"""Settings for the STR MCP Server."""

from typing import List, Optional

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings

from str_mcp_server.utils.pylogger import get_python_logger

logger = get_python_logger()

try:
    load_dotenv()
except Exception as e:
    logger.warning(f"Could not load .env file: {e}")


class Settings(BaseSettings):
    """Configuration settings for the STR MCP Server."""

    MCP_HOST: str = Field(default="localhost")
    MCP_PORT: int = Field(default=5001, ge=1024, le=65535)
    MCP_SSL_KEYFILE: Optional[str] = Field(default=None)
    MCP_SSL_CERTFILE: Optional[str] = Field(default=None)
    MCP_TRANSPORT_PROTOCOL: str = Field(default="http")
    PYTHON_LOG_LEVEL: str = Field(default="INFO")

    CORS_ENABLED: bool = Field(default=True)
    CORS_ORIGINS: List[str] = Field(default=["*"])
    CORS_CREDENTIALS: bool = Field(default=True)
    CORS_METHODS: List[str] = Field(default=["*"])
    CORS_HEADERS: List[str] = Field(default=["*"])

    ENABLE_AUTH: bool = Field(default=False)
    SESSION_SECRET: Optional[str] = Field(default=None)
    ENVIRONMENT: str = Field(default="development")

    TAVILY_API_KEY: str = Field(default="")
    WEB_SEARCH_TIMEOUT: float = Field(default=20.0, ge=1.0, le=120.0)
    WEB_SEARCH_MAX_RESULTS: int = Field(default=10, ge=1, le=50)
    WEB_SEARCH_MAX_SNIPPET_LENGTH: int = Field(default=4000, ge=100, le=50000)


def validate_config(settings: Settings) -> None:
    if not (1024 <= settings.MCP_PORT <= 65535):
        raise ValueError(
            f"MCP_PORT must be between 1024 and 65535, got {settings.MCP_PORT}"
        )

    valid_log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    if settings.PYTHON_LOG_LEVEL.upper() not in valid_log_levels:
        raise ValueError(
            f"PYTHON_LOG_LEVEL must be one of {valid_log_levels}, got {settings.PYTHON_LOG_LEVEL}"
        )

    valid_protocols = ["streamable-http", "sse", "http"]
    if settings.MCP_TRANSPORT_PROTOCOL not in valid_protocols:
        raise ValueError(
            f"MCP_TRANSPORT_PROTOCOL must be one of {valid_protocols}, got {settings.MCP_TRANSPORT_PROTOCOL}"
        )


settings = Settings()
