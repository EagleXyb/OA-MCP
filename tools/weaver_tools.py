from fastmcp import FastMCP
from clients.weaver_client import WeaverClient
from utils.logger import logger

weaver_client = WeaverClient()


def register_weaver_tools(mcp: FastMCP):
    @mcp.tool()
    def weaver_get_department_by_id(department_id: int) -> dict:
        """根据部门ID获取致远V5部门的详细信息。

        HTTP接口: GET /seeyon/rest/orgDepartment/{id}

        参数说明：
        - department_id: 部门ID，必填，整数类型

        返回部门详细信息（敏感字段已脱敏）。
        """
        try:
            return weaver_client.get_department_by_id(department_id=department_id)
        except Exception as e:
            logger.error(f"weaver_get_department_by_id error: {e}")
            return {
                "success": False,
                "data": None,
                "pagination": None,
                "error": {"message": str(e), "suggestion": "请检查department_id是否正确后重试"},
            }
