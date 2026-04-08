from typing import Optional, List
from pydantic import BaseModel, Field


class CustomerSearchQuery(BaseModel):
    name: Optional[str] = Field(default=None, description="客户名称（模糊搜索）")
    industry: Optional[str] = Field(default=None, description="行业")
    level: Optional[str] = Field(default=None, description="客户等级：A/B/C/D")
    limit: int = Field(default=10, ge=1, le=100, description="每页数量，最大100")
    offset: int = Field(default=0, ge=0, description="分页偏移量")


class CustomerDetailQuery(BaseModel):
    customer_id: str = Field(..., description="客户ID")


class FollowRecordRequest(BaseModel):
    customer_id: str = Field(..., description="客户ID")
    content: str = Field(..., description="跟进内容", min_length=1, max_length=5000)
    follow_type: str = Field(
        default="visit",
        description="跟进方式：visit-拜访, call-电话, wechat-微信, email-邮件, other-其他",
        pattern="^(visit|call|wechat|email|other)$",
    )
    next_follow_date: Optional[str] = Field(default=None, description="下次跟进日期，格式：YYYY-MM-DD")


class SalesStatQuery(BaseModel):
    start_date: str = Field(..., description="开始日期，格式：YYYY-MM-DD")
    end_date: str = Field(..., description="结束日期，格式：YYYY-MM-DD")
    department_id: Optional[str] = Field(default=None, description="部门ID，为空则查询全部")
    group_by: str = Field(
        default="month",
        description="分组方式：day-按天, week-按周, month-按月",
        pattern="^(day|week|month)$",
    )
