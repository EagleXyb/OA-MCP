# OA-MCP 企业集成服务项目文档

## 一、项目概述

### 1.1 项目定位

本项目是基于 MCP（Model Context Protocol）协议的企业 OA/CRM 系统集成服务，旨在为 AI Agent 提供安全、标准化、可发现的接口调用能力。通过 MCP 协议，AI Agent 可以直接调用企业内部的 OA 审批、CRM 客户管理等业务系统，实现查审批、查客户、提流程、写跟进记录等业务能力。

### 1.2 技术架构

```
AI Agent ←→ MCP Client ←→ MCP Server ←→ OA/CRM 网关 ←→ 实际业务系统
```

- **MCP Server**：基于 FastMCP 框架构建的轻量级服务
- **OA Client**：封装 OA 系统 API 调用的客户端
- **CRM Client**：封装 CRM 系统 API 调用的客户端
- **Tools**：业务能力抽象层，每项能力对应一个 MCP Tool
- **Schemas**：Pydantic 数据模型，用于参数校验
- **Utils**：日志、错误处理、敏感数据脱敏等通用工具

### 1.3 技术栈

| 组件 | 技术选型 | 说明 |
|------|----------|------|
| 框架 | FastMCP 3.2.2 | 官方推荐的 Python MCP 框架 |
| 参数校验 | Pydantic 2.12 | 强类型验证和数据模型 |
| HTTP 请求 | requests | 同步 HTTP 调用 |
| 配置管理 | python-dotenv | 环境变量配置 |
| 日志 | utils.logger | 自定义日志模块 |

---

## 二、业务逻辑

### 2.1 业务域划分

项目将企业能力按系统划分为三大 Tool 组：

#### OA 能力（4个工具）

| 工具名称 | 功能描述 | 操作类型 |
|----------|----------|----------|
| oa_get_approval_list | 获取 OA 审批列表，支持状态筛选和分页 | 只读 |
| oa_start_approval | 发起 OA 审批流程 | 写操作 |
| oa_get_user_info | 获取员工信息，支持按 ID 或姓名查询 | 只读 |
| oa_get_department | 获取部门结构，支持查询子部门 | 只读 |

#### CRM 能力（4个工具）

| 工具名称 | 功能描述 | 操作类型 |
|----------|----------|----------|
| crm_search_customer | 搜索客户，支持多条件筛选和分页 | 只读 |
| crm_get_customer_detail | 获取客户详细信息 | 只读 |
| crm_create_follow_record | 新增客户跟进记录 | 写操作 |
| crm_get_sales_stat | 获取销售统计数据 | 只读 |

#### 通用能力（2个工具）

| 工具名称 | 功能描述 | 操作类型 |
|----------|----------|----------|
| common_search_all | 跨系统搜索 OA 和 CRM | 只读 |
| common_notify_user | 向用户发送消息通知 | 写操作 |

### 2.2 核心业务规则

#### 审批状态流转
- `pending`：待审批，等待审批人处理
- `completed`：已完成，审批通过
- `rejected`：已拒绝，审批未通过

#### 客户等级体系
- A 级：重点客户，高价值客户
- B 级：潜力客户，有跟进价值
- C 级：普通客户，常规跟进
- D 级：低价值客户，减少投入

#### 跟进方式分类
- `visit`：实地拜访
- `call`：电话沟通
- `wechat`：微信沟通
- `email`：邮件沟通
- `other`：其他方式

### 2.3 敏感数据处理

系统自动对以下敏感字段进行脱敏处理：
- 手机号（phone/mobile）
- 邮箱（email）
- 身份证号（id_card）
- 银行卡号（bank_card）

脱敏规则：
- 长度 ≤4 的字段：直接显示为 `****`
- 长度 >4 的字段：显示前2位 + `****` + 后2位，如 `13****89`

---

## 三、接口调用逻辑

### 3.1 OA Client 接口

#### 3.1.1 get_approvals - 获取审批列表

```python
def get_approvals(self, status: str = "pending", limit: int = 10, offset: int = 0) -> dict
```

**请求参数**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| status | string | 否 | 审批状态：`pending`/`completed`/`rejected`，默认 `pending` |
| limit | int | 否 | 每页数量，默认 10，最大 100 |
| offset | int | 否 | 分页偏移量，默认 0 |

**调用流程**：
1. 构造 GET 请求到 `/approvals` 端点
2. 携带 Bearer Token 鉴权头
3. 传递查询参数（status, limit, offset）
4. 接收响应后，对数据中的敏感字段进行脱敏
5. 封装分页信息并返回

**API 请求示例**：
```
GET /api/approvals?status=pending&limit=10&offset=0
Authorization: Bearer {OA_API_KEY}
```

**响应格式**：
```json
{
  "success": true,
  "data": [
    {
      "approval_id": "APT001",
      "title": "请假申请",
      "status": "pending",
      "applicant": "张三",
      "create_time": "2026-04-09 10:00:00"
    }
  ],
  "pagination": {
    "total": 50,
    "limit": 10,
    "offset": 0,
    "has_more": true
  },
  "error": null
}
```

#### 3.1.2 start_approval - 发起审批

```python
def start_approval(self, template_id: str, title: str, reason: str, approver_ids: list) -> dict
```

**请求参数**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| template_id | string | 是 | 审批模板 ID |
| title | string | 是 | 审批标题，1-200字 |
| reason | string | 是 | 申请理由，1-2000字 |
| approver_ids | list | 是 | 审批人 ID 列表，至少 1 人 |

**调用流程**：
1. 构造 POST 请求到 `/approvals` 端点
2. 携带 Bearer Token 鉴权头
3. 传递 JSON 请求体
4. 封装成功响应并返回

**API 请求示例**：
```
POST /api/approvals
Authorization: Bearer {OA_API_KEY}
Content-Type: application/json

{
  "template_id": "TPL_LEAVE",
  "title": "年假申请",
  "reason": "因个人事务需要请假",
  "approver_ids": ["MGR001"]
}
```

#### 3.1.3 get_user_info - 获取员工信息

```python
def get_user_info(self, user_id: Optional[str] = None, name: Optional[str] = None) -> dict
```

**请求参数**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| user_id | string | 否 | 员工 ID，与 name 二选一 |
| name | string | 否 | 员工姓名，与 user_id 二选一 |

**调用流程**：
1. 构造 GET 请求到 `/users` 端点
2. 携带 Bearer Token 鉴权头
3. 传递查询参数
4. 对响应数据中的敏感字段（手机、邮箱等）进行脱敏处理
5. 返回脱敏后的员工信息

#### 3.1.4 get_department - 获取部门结构

```python
def get_department(self, parent_id: Optional[str] = None, include_children: bool = False) -> dict
```

**请求参数**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| parent_id | string | 否 | 父部门 ID，为空则查询根部门 |
| include_children | bool | 否 | 是否包含子部门，默认 False |

### 3.2 CRM Client 接口

#### 3.2.1 search_customer - 搜索客户

```python
def search_customer(self, name: Optional[str] = None, industry: Optional[str] = None, 
                   level: Optional[str] = None, limit: int = 10, offset: int = 0) -> dict
```

**请求参数**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| name | string | 否 | 客户名称（模糊搜索） |
| industry | string | 否 | 行业 |
| level | string | 否 | 客户等级：`A`/`B`/`C`/`D` |
| limit | int | 否 | 每页数量，默认 10，最大 100 |
| offset | int | 否 | 分页偏移量，默认 0 |

#### 3.2.2 get_customer_detail - 获取客户详情

```python
def get_customer_detail(self, customer_id: str) -> dict
```

**请求参数**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| customer_id | string | 是 | 客户 ID |

**调用流程**：
1. 构造 GET 请求到 `/customers/{customer_id}` 端点
2. 携带 Bearer Token 鉴权头
3. 对响应数据进行敏感字段脱敏
4. 返回客户详细信息

#### 3.2.3 create_follow_record - 新增跟进记录

```python
def create_follow_record(self, customer_id: str, content: str, 
                        follow_type: str = "visit", next_follow_date: Optional[str] = None) -> dict
```

**请求参数**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| customer_id | string | 是 | 客户 ID |
| content | string | 是 | 跟进内容，1-5000字 |
| follow_type | string | 否 | 跟进方式，默认 `visit` |
| next_follow_date | string | 否 | 下次跟进日期，格式 YYYY-MM-DD |

#### 3.2.4 get_sales_stat - 获取销售统计

```python
def get_sales_stat(self, start_date: str, end_date: str, 
                 department_id: Optional[str] = None, group_by: str = "month") -> dict
```

**请求参数**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| start_date | string | 是 | 开始日期，格式 YYYY-MM-DD |
| end_date | string | 是 | 结束日期，格式 YYYY-MM-DD |
| department_id | string | 否 | 部门 ID，为空则查询全部 |
| group_by | string | 否 | 分组方式：`day`/`week`/`month`，默认 `month` |

---

## 四、系统流程

### 4.1 MCP Server 启动流程

```
1. 加载配置文件 (.env)
   ↓
2. 初始化 FastMCP Server
   ↓
3. 注册 OA Tools (4个)
   ↓
4. 注册 CRM Tools (4个)
   ↓
5. 注册 Common Tools (2个)
   ↓
6. 启动传输层 (stdio / streamable-http)
```

**启动日志示例**：
```
2026-04-09 10:39:08 | INFO     | MCP Server 'EnterpriseIntegrationMCP' v1.0.0 initialized
2026-04-09 10:39:08 | INFO     | Starting MCP Server with stdio transport
```

### 4.2 Tool 调用完整流程

以 `oa_get_approval_list` 为例：

```
1. MCP Client 发送请求
   {
     "name": "oa_get_approval_list",
     "arguments": {
       "status": "pending",
       "limit": 10,
       "offset": 0
     }
   }
   
2. FastMCP 分发到 oa_tools.py
   ↓
3. 工具函数参数校验 (Pydantic ApprovalQuery)
   - status: "pending" ✓
   - limit: 10 (范围1-100) ✓
   - offset: 0 ✓
   ↓
4. 调用 OAClient.get_approvals()
   - 构造 HTTP 请求
   - 添加鉴权头
   - 发送 GET /approvals 请求
   ↓
5. 接收 OA 系统响应
   ↓
6. 数据脱敏处理
   - 检查敏感字段列表
   - 手机号、邮箱等字段脱敏
   ↓
7. 封装分页信息
   - total: 总数
   - limit: 本次返回数
   - offset: 偏移量
   - has_more: 是否有更多
   ↓
8. 返回标准化响应
   {
     "success": true,
     "data": [...],
     "pagination": {...},
     "error": null
   }
```

### 4.3 错误处理流程

```
1. Tool 调用发生异常
   ↓
2. 记录错误日志 (logger.error)
   ↓
3. 错误分类处理
   ├─ TIMEOUT: 请求超时
   ├─ CONNECTION_ERROR: 连接失败
   ├─ AUTH_FAILED: 认证失败 (401)
   ├─ FORBIDDEN: 权限不足 (403)
   ├─ NOT_FOUND: 接口不存在 (404)
   └─ HTTP_ERROR: 其他 HTTP 错误
   ↓
4. 构造错误响应
   {
     "success": false,
     "data": null,
     "pagination": null,
     "error": {
       "message": "错误描述",
       "suggestion": "建议操作",
       "code": "错误代码"
     }
   }
   ↓
5. 返回错误响应
```

### 4.4 跨系统搜索流程

`common_search_all` 工具同时查询 OA 和 CRM：

```
1. 接收搜索关键词
   ↓
2. 并行调用 OA 和 CRM
   ├─ OA: oa_client.get_user_info(name=keyword)
   └─ CRM: crm_client.search_customer(name=keyword)
   ↓
3. 汇总两个系统的结果
   ↓
4. 返回统一的响��结��
   {
     "success": true,
     "data": {
       "oa": {"source": "OA系统", "results": [...]},
       "crm": {"source": "CRM系统", "results": [...], "pagination": {...}}
     },
     "pagination": null,
     "error": null
   }
```

---

## 五、数据模型

### 5.1 OA Schema

#### ApprovalQuery
```python
class ApprovalQuery(BaseModel):
    status: str = Field(default="pending", pattern="^(pending|completed|rejected)$")
    limit: int = Field(default=10, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
```

#### StartApprovalRequest
```python
class StartApprovalRequest(BaseModel):
    template_id: str
    title: str = Field(min_length=1, max_length=200)
    reason: str = Field(min_length=1, max_length=2000)
    approver_ids: List[str] = Field(min_length=1)
```

#### UserInfoQuery
```python
class UserInfoQuery(BaseModel):
    user_id: Optional[str]
    name: Optional[str]
```

#### DepartmentQuery
```python
class DepartmentQuery(BaseModel):
    parent_id: Optional[str]
    include_children: bool = Field(default=False)
```

### 5.2 CRM Schema

#### CustomerSearchQuery
```python
class CustomerSearchQuery(BaseModel):
    name: Optional[str]
    industry: Optional[str]
    level: Optional[str] = Field(pattern="^(A|B|C|D)$")
    limit: int = Field(default=10, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
```

#### FollowRecordRequest
```python
class FollowRecordRequest(BaseModel):
    customer_id: str
    content: str = Field(min_length=1, max_length=5000)
    follow_type: str = Field(default="visit", pattern="^(visit|call|wechat|email|other)$")
    next_follow_date: Optional[str]
```

#### SalesStatQuery
```python
class SalesStatQuery(BaseModel):
    start_date: str
    end_date: str
    department_id: Optional[str]
    group_by: str = Field(default="month", pattern="^(day|week|month)$")
```

---

## 六、响应格式规范

### 6.1 成功响应

```json
{
  "success": true,
  "data": [...] 或 {...},
  "pagination": {
    "total": 100,
    "limit": 10,
    "offset": 0,
    "has_more": true
  },
  "error": null
}
```

### 6.2 错误响应

```json
{
  "success": false,
  "data": null,
  "pagination": null,
  "error": {
    "message": "OA系统认证失败",
    "suggestion": "请检查OA API Key是否正确",
    "code": "AUTH_FAILED"
  }
}
```

---

## 七、配置说明

### 7.1 环境变量配置

在项目根目录创建 `.env` 文件：

```env
# OA 系统配置
OA_BASE_URL=https://oa.example.com/api
OA_API_KEY=your_oa_api_key
OA_TIMEOUT=30

# CRM 系统配置
CRM_BASE_URL=https://crm.example.com/api
CRM_API_KEY=your_crm_api_key
CRM_TIMEOUT=30

# MCP Server 配置
MCP_SERVER_NAME=EnterpriseIntegrationMCP
MCP_SERVER_VERSION=1.0.0
MCP_TRANSPORT=stdio
MCP_HOST=0.0.0.0
MCP_PORT=8000

# 日志配置
LOG_LEVEL=INFO

# 敏感字段配置（逗号分隔）
SENSITIVE_FIELDS=phone,mobile,email,id_card,bank_card

# 分页配置
DEFAULT_PAGE_SIZE=10
MAX_PAGE_SIZE=100
```

### 7.2 配置项说明

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| OA_BASE_URL | OA 系统 API 基础地址 | https://oa.example.com/api |
| OA_API_KEY | OA 系统 API 密钥 | - |
| CRM_BASE_URL | CRM 系统 API 基础地址 | https://crm.example.com/api |
| CRM_API_KEY | CRM 系统 API 密钥 | - |
| MCP_TRANSPORT | 传输方式 | stdio |
| SENSITIVE_FIELDS | 敏感字段列表 | phone,mobile,email,id_card,bank_card |

---

## 八、部署指南

### 8.1 开发环境运行

```bash
# 安装依赖
pip install -r requirements.txt

# 运行 MCP Server（stdio 模式）
python main.py
```

### 8.2 生产环境运行

```bash
# 使用 HTTP 传输模式
set MCP_TRANSPORT=streamable-http
set MCP_PORT=8000

python main.py
```

### 8.3 使用 Docker 部署（可选）

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

---

## 九、安全最佳实践

1. **鉴权管理**
   - 使用 Bearer Token 进行 API 鉴权
   - 敏感操作要求二次确认

2. **敏感数据保护**
   - 自动对敏感字段进行脱敏处理
   - 禁止在日志中输出敏感信息

3. **输入校验**
   - 所有参数使用 Pydantic 进行强校验
   - 对输入进行 XSS 过滤（sanitize_input）

4. **错误处理**
   - 统一错误响应格式
   - 错误信息附带建议操作

5. **日志审计**
   - 记录所有 API 调用日志
   - 记录错误堆栈信息

---

## 十、常见问题

### 10.1 连接超时
**问题**：OA/CRM 系统请求超时
**建议**：检查网络连通性，增加超时配置

### 10.2 认证失败
**问题**：返回 401 错误
**建议**：检查 API Key 是否正确

### 10.3 权限不足
**问题**：返回 403 错误
**建议**：联系管理员开通相应权限

### 10.4 接口不存在
**问题**：返回 404 错误
**建议**：检查请求路径配置是否正确