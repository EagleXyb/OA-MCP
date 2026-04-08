from typing import Optional
from fastmcp import FastMCP
from clients.crm_client import CRMClient
from schemas.crm_schemas import (
    CustomerSearchQuery,
    CustomerDetailQuery,
    FollowRecordRequest,
    SalesStatQuery,
)
from utils.logger import logger

crm_client = CRMClient()


def register_crm_tools(mcp: FastMCP):
    @mcp.tool()
    def crm_search_customer(
        name: str = "",
        industry: str = "",
        level: str = "",
        limit: int = 10,
        offset: int = 0,
    ) -> dict:
        """搜索CRM客户。支持按名称、行业、等级筛选，支持分页。

        参数说明：
        - name: 客户名称（模糊搜索）
        - industry: 行业筛选
        - level: 客户等级，可选值：A/B/C/D
        - limit: 每页返回数量，范围1-100，默认10
        - offset: 分页偏移量，默认0

        返回客户列表和分页信息（敏感字段已脱敏）。
        """
        try:
            query = CustomerSearchQuery(
                name=name if name else None,
                industry=industry if industry else None,
                level=level if level else None,
                limit=limit,
                offset=offset,
            )
            return crm_client.search_customer(
                name=query.name,
                industry=query.industry,
                level=query.level,
                limit=query.limit,
                offset=query.offset,
            )
        except Exception as e:
            logger.error(f"crm_search_customer error: {e}")
            return {
                "success": False,
                "data": None,
                "pagination": None,
                "error": {"message": str(e), "suggestion": "请检查参数是否正确后重试"},
            }

    @mcp.tool()
    def crm_get_customer_detail(customer_id: str) -> dict:
        """获取CRM客户详细信息。

        参数说明：
        - customer_id: 客户ID，必填

        返回客户完整信息（敏感字段已脱敏）。
        """
        try:
            query = CustomerDetailQuery(customer_id=customer_id)
            return crm_client.get_customer_detail(customer_id=query.customer_id)
        except Exception as e:
            logger.error(f"crm_get_customer_detail error: {e}")
            return {
                "success": False,
                "data": None,
                "pagination": None,
                "error": {"message": str(e), "suggestion": "请检查customer_id是否正确"},
            }

    @mcp.tool()
    def crm_create_follow_record(
        customer_id: str,
        content: str,
        follow_type: str = "visit",
        next_follow_date: str = "",
    ) -> dict:
        """新增CRM客户跟进记录。此为写操作，请确认参数无误后再调用。

        参数说明：
        - customer_id: 客户ID，必填
        - content: 跟进内容，1-5000字，必填
        - follow_type: 跟进方式，可选值：visit(拜访)、call(电话)、wechat(微信)、email(邮件)、other(其他)，默认visit
        - next_follow_date: 下次跟进日期，格式YYYY-MM-DD，可选

        返回创建的跟进记录信息。
        """
        try:
            req = FollowRecordRequest(
                customer_id=customer_id,
                content=content,
                follow_type=follow_type,
                next_follow_date=next_follow_date if next_follow_date else None,
            )
            return crm_client.create_follow_record(
                customer_id=req.customer_id,
                content=req.content,
                follow_type=req.follow_type,
                next_follow_date=req.next_follow_date,
            )
        except Exception as e:
            logger.error(f"crm_create_follow_record error: {e}")
            return {
                "success": False,
                "data": None,
                "pagination": None,
                "error": {"message": str(e), "suggestion": "请检查参数是否正确后重试"},
            }

    @mcp.tool()
    def crm_get_sales_stat(
        start_date: str, end_date: str, department_id: str = "", group_by: str = "month"
    ) -> dict:
        """获取CRM销售统计数据。支持按时间范围、部门筛选和分组方式查询。

        参数说明：
        - start_date: 开始日期，格式YYYY-MM-DD，必填
        - end_date: 结束日期，格式YYYY-MM-DD，必填
        - department_id: 部门ID，为空则查询全部
        - group_by: 分组方式，可选值：day(按天)、week(按周)、month(按月)，默认month

        返回销售统计汇总数据。
        """
        try:
            query = SalesStatQuery(
                start_date=start_date,
                end_date=end_date,
                department_id=department_id if department_id else None,
                group_by=group_by,
            )
            return crm_client.get_sales_stat(
                start_date=query.start_date,
                end_date=query.end_date,
                department_id=query.department_id,
                group_by=query.group_by,
            )
        except Exception as e:
            logger.error(f"crm_get_sales_stat error: {e}")
            return {
                "success": False,
                "data": None,
                "pagination": None,
                "error": {"message": str(e), "suggestion": "请检查日期格式和参数是否正确"},
            }
