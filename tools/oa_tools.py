from fastmcp import FastMCP
from clients.oa_client import OAClient
from schemas.oa_schemas import ApprovalQuery, StartApprovalRequest, UserInfoQuery, DepartmentQuery
from utils.logger import logger

oa_client = OAClient()


def register_oa_tools(mcp: FastMCP):
    @mcp.tool()
    def oa_get_approval_list(status: str = "pending", limit: int = 10, offset: int = 0) -> dict:
        """获取OA审批列表。支持按状态筛选和分页查询。

        参数说明：
        - status: 审批状态，可选值：pending(待办)、completed(已办)、rejected(已拒绝)，默认pending
        - limit: 每页返回数量，范围1-100，默认10
        - offset: 分页偏移量，默认0

        返回包含审批列表和分页信息的JSON结构。
        """
        try:
            query = ApprovalQuery(status=status, limit=limit, offset=offset)
            return oa_client.get_approvals(
                status=query.status, limit=query.limit, offset=query.offset
            )
        except Exception as e:
            logger.error(f"oa_get_approval_list error: {e}")
            return {
                "success": False,
                "data": None,
                "pagination": None,
                "error": {"message": str(e), "suggestion": "请检查参数是否正确后重试"},
            }

    @mcp.tool()
    def oa_start_approval(
        template_id: str, title: str, reason: str, approver_ids: list[str]
    ) -> dict:
        """发起OA审批流程。此为写操作，请确认参数无误后再调用。

        参数说明：
        - template_id: 审批模板ID，必填
        - title: 审批标题，1-200字，必填
        - reason: 申请理由，1-2000字，必填
        - approver_ids: 审批人ID列表，至少1人，必填

        返回创建的审批单信息。
        """
        try:
            req = StartApprovalRequest(
                template_id=template_id,
                title=title,
                reason=reason,
                approver_ids=approver_ids,
            )
            return oa_client.start_approval(
                template_id=req.template_id,
                title=req.title,
                reason=req.reason,
                approver_ids=req.approver_ids,
            )
        except Exception as e:
            logger.error(f"oa_start_approval error: {e}")
            return {
                "success": False,
                "data": None,
                "pagination": None,
                "error": {"message": str(e), "suggestion": "请检查参数是否正确后重试"},
            }

    @mcp.tool()
    def oa_get_user_info(user_id: str = "", name: str = "") -> dict:
        """获取OA员工信息。支持按员工ID或姓名查询，二选一。

        参数说明：
        - user_id: 员工ID，与name二选一
        - name: 员工姓名，与user_id二选一

        返回员工基本信息（敏感字段已脱敏）。
        """
        try:
            query = UserInfoQuery(
                user_id=user_id if user_id else None,
                name=name if name else None,
            )
            return oa_client.get_user_info(user_id=query.user_id, name=query.name)
        except Exception as e:
            logger.error(f"oa_get_user_info error: {e}")
            return {
                "success": False,
                "data": None,
                "pagination": None,
                "error": {"message": str(e), "suggestion": "请提供user_id或name参数后重试"},
            }

    @mcp.tool()
    def oa_get_department(parent_id: str = "", include_children: bool = False) -> dict:
        """获取OA部门结构。支持查询子部门和展开子级。

        参数说明：
        - parent_id: 父部门ID，为空则查询根部门
        - include_children: 是否包含子部门，默认False

        返回部门树结构信息。
        """
        try:
            query = DepartmentQuery(
                parent_id=parent_id if parent_id else None,
                include_children=include_children,
            )
            return oa_client.get_department(
                parent_id=query.parent_id,
                include_children=query.include_children,
            )
        except Exception as e:
            logger.error(f"oa_get_department error: {e}")
            return {
                "success": False,
                "data": None,
                "pagination": None,
                "error": {"message": str(e), "suggestion": "请检查参数是否正确后重试"},
            }
