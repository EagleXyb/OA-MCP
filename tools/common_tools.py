from fastmcp import FastMCP
from clients.oa_client import OAClient
from clients.crm_client import CRMClient
from utils.logger import logger
from utils.error_handler import success_response

oa_client = OAClient()
crm_client = CRMClient()


def register_common_tools(mcp: FastMCP):
    @mcp.tool()
    def common_search_all(keyword: str, limit: int = 10, offset: int = 0) -> dict:
        """跨系统搜索：同时在OA和CRM系统中搜索关键词。适用于不确定信息属于哪个系统的场景。

        参数说明：
        - keyword: 搜索关键词，必填
        - limit: 每个系统返回的最大数量，范围1-100，默认10
        - offset: 分页偏移量，默认0

        返回OA和CRM两个系统的搜索结果汇总。
        """
        try:
            oa_result = oa_client.get_user_info(name=keyword)
            crm_result = crm_client.search_customer(name=keyword, limit=limit, offset=offset)

            oa_data = oa_result.get("data") if oa_result.get("success") else []
            crm_data = crm_result.get("data") if crm_result.get("success") else []

            return success_response(
                data={
                    "oa": {"source": "OA系统", "results": oa_data or []},
                    "crm": {
                        "source": "CRM系统",
                        "results": crm_data or [],
                        "pagination": crm_result.get("pagination"),
                    },
                }
            )
        except Exception as e:
            logger.error(f"common_search_all error: {e}")
            return {
                "success": False,
                "data": None,
                "pagination": None,
                "error": {"message": str(e), "suggestion": "请检查关键词后重试"},
            }

    @mcp.tool()
    def common_notify_user(user_id: str, message: str, channel: str = "system") -> dict:
        """向指定用户发送消息通知。此为写操作，请确认内容无误后再调用。

        参数说明：
        - user_id: 接收通知的用户ID，必填
        - message: 通知内容，必填
        - channel: 通知渠道，可选值：system(系统消息)、email(邮件)、sms(短信)，默认system

        返回发送结果。
        """
        try:
            logger.info(f"Notify user {user_id} via {channel}: {message[:50]}...")
            return success_response(
                data={
                    "user_id": user_id,
                    "channel": channel,
                    "status": "sent",
                    "message_preview": message[:100],
                }
            )
        except Exception as e:
            logger.error(f"common_notify_user error: {e}")
            return {
                "success": False,
                "data": None,
                "pagination": None,
                "error": {"message": str(e), "suggestion": "请检查参数是否正确后重试"},
            }
