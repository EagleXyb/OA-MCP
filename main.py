from fastmcp import FastMCP
from config import settings
from tools.oa_tools import register_oa_tools
from tools.crm_tools import register_crm_tools
from tools.common_tools import register_common_tools
from utils.logger import logger

mcp = FastMCP(
    name=settings.MCP_SERVER_NAME,
    version=settings.MCP_SERVER_VERSION,
    description="MCP Server for OA & CRM Enterprise Integration - 支持OA审批、员工查询、CRM客户管理、销售统计等企业业务",
)

register_oa_tools(mcp)
register_crm_tools(mcp)
register_common_tools(mcp)

logger.info(
    f"MCP Server '{settings.MCP_SERVER_NAME}' v{settings.MCP_SERVER_VERSION} initialized"
)


if __name__ == "__main__":
    if settings.MCP_TRANSPORT == "streamable-http":
        logger.info(
            f"Starting MCP Server with StreamableHTTP on {settings.MCP_HOST}:{settings.MCP_PORT}"
        )
        mcp.run(transport="streamable-http", host=settings.MCP_HOST, port=settings.MCP_PORT)
    else:
        logger.info("Starting MCP Server with stdio transport")
        mcp.run()
