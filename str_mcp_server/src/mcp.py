"""STR MCP Server — registers the three STR analysis tools."""

from fastmcp import FastMCP

from str_mcp_server.src.settings import settings
from str_mcp_server.src.tools.cap_rate_tool import cap_rate
from str_mcp_server.src.tools.calc_return_tool import calc_return
from str_mcp_server.src.tools.search_zillow_tool import search_zillow
from str_mcp_server.utils.pylogger import force_reconfigure_all_loggers, get_python_logger

logger = get_python_logger()


class STRMCPServer:
    """STR MCP Server providing short-term rental analysis tools."""

    def __init__(self):
        try:
            self.mcp = FastMCP("str-mcp-server")
            force_reconfigure_all_loggers(settings.PYTHON_LOG_LEVEL)
            self._register_mcp_tools()
            logger.info("STR MCP Server initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize STR MCP Server: {e}")
            raise

    def _register_mcp_tools(self) -> None:
        """Register the three STR analysis tools."""
        self.mcp.tool()(search_zillow)
        self.mcp.tool()(calc_return)
        self.mcp.tool()(cap_rate)
        logger.info("Registered tools: search_zillow, calc_return, cap_rate")
