from typing import Optional
from pydantic import BaseModel, Field


class WeaverDepartmentInfo(BaseModel):
    """致远部门信息模型"""
    id: int = Field(..., description="部门ID")
    name: str = Field(..., description="部门名称")
    code: Optional[str] = Field(default=None, description="部门代码")
    orgAccountId: Optional[int] = Field(default=None, description="所属单位ID")
    superior: Optional[int] = Field(default=None, description="上级部门ID")
    status: Optional[int] = Field(default=None, description="状态：1正常 2停用")
    enabled: Optional[bool] = Field(default=None, description="是否启用")
    createTime: Optional[str] = Field(default=None, description="创建时间")
    updateTime: Optional[str] = Field(default=None, description="修改时间")
    description: Optional[str] = Field(default=None, description="描述")
    path: Optional[str] = Field(default=None, description="路径")
    sortId: Optional[int] = Field(default=None, description="排序号")
