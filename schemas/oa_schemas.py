from typing import Optional, List
from pydantic import BaseModel, Field


class ApprovalQuery(BaseModel):
    status: str = Field(
        default="pending",
        description="审批状态：pending-待办, completed-已办, rejected-已拒绝",
        pattern="^(pending|completed|rejected)$",
    )
    limit: int = Field(default=10, ge=1, le=100, description="每页数量，最大100")
    offset: int = Field(default=0, ge=0, description="分页偏移量")


class StartApprovalRequest(BaseModel):
    template_id: str = Field(..., description="审批模板ID")
    title: str = Field(..., description="审批标题", min_length=1, max_length=200)
    reason: str = Field(..., description="申请理由", min_length=1, max_length=2000)
    approver_ids: List[str] = Field(..., description="审批人ID列表", min_length=1)


class UserInfoQuery(BaseModel):
    user_id: Optional[str] = Field(default=None, description="员工ID，与name二选一")
    name: Optional[str] = Field(default=None, description="员工姓名，与user_id二选一")


class DepartmentQuery(BaseModel):
    parent_id: Optional[str] = Field(default=None, description="父部门ID，为空则查询根部门")
    include_children: bool = Field(default=False, description="是否包含子部门")
