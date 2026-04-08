# 主题：搭建从 0 到 1 的 Agent + OA/CRM 集成 MCP 服务，包括整体定位、核心业务逻辑、落地流程、技术栈推荐、项目结构、最小可运行代码示例以及 Agent 调用逻辑等内容

下面给你一套**可直接落地、从 0 到 1 搭建 Agent + OA/CRM 集成 MCP 服务**的完整方案：

**业务逻辑 + 落地流程 + 技术架构 + 代码骨架**全部一次性给齐，你照着做就能跑起来。



***

# 一、整体定位：你要做的是什么

**MCP = Model Context Protocol**

作用：让大模型 Agent 能**安全、标准化、可发现**地调用你的 OA、CRM、ERP 等内部系统。

你要做的是：



1. 一个 **MCP Server**

2. 封装 OA / CRM / 其他业务系统的 API 为 **MCP Tools**

3. 让 AI Agent 通过 MCP 协议调用这些工具，实现：

* 查审批

* 查客户

* 提流程

* 写跟进记录

* 同步数据

* 自动报表



***

# 二、核心业务逻辑（最关键）

## 1. 业务域划分

把系统按能力拆成 **Tool 集合**，MCP 天然适合这种结构：

### OA 能力（Tool 组）



* `oa_get_approval_list`：我的待办 / 已办

* `oa_start_approval`：发起审批

* `oa_get_user_info`：获取员工信息

* `oa_get_department`：获取部门结构

### CRM 能力（Tool 组）



* `crm_search_customer`：搜索客户

* `crm_get_customer_detail`：客户详情

* `crm_create_follow_record`：新增跟进记录

* `crm_get_sales_stat`：销售统计

### 通用能力



* `common_search_all`：跨系统搜索

* `common_notify_user`：发消息 / 提醒

## 2. 数据流逻辑



```
AI Agent ←→ MCP Client ←→ MCP Server ←→ OA/CRM 网关 ←→ 实际业务系统
```

关键点：



* **MCP 只做标准化暴露，不做业务逻辑**

* 业务逻辑放在你的 **API 网关 / 集成服务**

* MCP 做：鉴权、参数校验、返回格式标准化、错误包装

## 3. 安全逻辑（必须）



* 统一 Token / OAuth2 鉴权

* 接口细粒度权限：谁能调用什么 Tool

* 敏感字段脱敏（手机号、金额）

* 操作日志全记录

* 禁止 Agent 随意删改数据（默认只读，写操作加二次确认）



***

# 三、落地流程（4 阶段，可直接排期）

## Phase 1：环境与基础 MCP Server 搭建（1–2 天）

目标：跑通最小 MCP 服务



1. 选择技术栈：**Python + FastMCP**（最快）

2. 初始化 MCP Server

3. 实现 1 个测试 Tool（如 `hello_world`）

4. 测试 MCP 传输（stdio / HTTP）

5. 接入文档规范（JSON 输出）

## Phase 2：对接 OA/CRM 底层接口（2–3 天）



1. 梳理 OA / CRM OpenAPI

2. 封装统一客户端：

* `OAClient`

* `CRMKClient`

1. 统一异常处理

2. 统一分页、返回结构

3. 本地测试调用真实系统接口

## Phase 3：封装为 MCP Tools（1–2 天）

每个业务能力 = 一个 `@mcp.tool`

包含：



* 名称

* 描述（给 Agent 看）

* 输入参数（Pydantic/Zod）

* 调用客户端

* 标准化返回

* 错误捕获

## Phase 4：接入 Agent + 联调 + 评估（2–3 天）



1. 将 MCP Server 注册到 AI Agent

2. 做意图识别：

* “查我的审批” → 调用 OA

* “查 XX 客户” → 调用 CRM

1. 测试多轮对话、分页、跨系统查询

2. 按 MCP 评估指南做自动化测试

## Phase 5：上线与运维（1 天）



* 部署 MCP Server（Docker/PM2）

* 配置 HTTPS + 鉴权

* 日志、监控、限流

* 权限矩阵



***

# 四、技术栈推荐（最稳最快）

## 后端



* **Python + FastMCP**（官方推荐，开发最快）

* Pydantic 做参数校验

* requests /aiohttp 调用 OA/CRM

* 可加 Redis 做缓存

## 传输方式



* 开发：**stdio**

* 生产：**streamable HTTP**（长连接，适合 Agent 调用）

## 输出格式



* 全部返回 **JSON**（Agent 解析最稳）

* 禁止复杂 Markdown（只用于展示）



***

# 五、项目结构（直接可建）



```
mcp-enterprise-integration/

├── main.py                # MCP Server 入口

├── clients/

│   ├── oa\_client.py       # OA 接口封装

│   └── crm\_client.py      # CRM 接口封装

├── tools/

│   ├── oa\_tools.py

│   ├── crm\_tools.py

│   └── common\_tools.py

├── schemas/               # Pydantic 模型

│   ├── oa\_schemas.py

│   └── crm\_schemas.py

├── config.py              # 地址、密钥、超时

└── utils/

&#x20;   ├── auth.py

&#x20;   ├── error\_handler.py

&#x20;   └── logger.py
```



***

# 六、最小可运行代码示例（Python FastMCP）

## 1. 安装依赖



```
pip install fastmcp pydantic requests python-dotenv
```

## 2. main.py（MCP Server 入口）



```
from fastmcp import FastMCP

from tools.oa\_tools import register\_oa\_tools

from tools.crm\_tools import register\_crm\_tools

mcp = FastMCP(

&#x20;   name="EnterpriseIntegrationMCP",

&#x20;   version="1.0.0",

&#x20;   description="MCP server for OA & CRM integration"

)

\# 注册工具

register\_oa\_tools(mcp)

register\_crm\_tools(mcp)

if \_\_name\_\_ == "\_\_main\_\_":

&#x20;   mcp.run()
```

## 3. oa\_tools.py 示例



```
from fastmcp import Context

from pydantic import BaseModel

from clients.oa\_client import OAClient

oa\_client = OAClient()

class ApprovalQuery(BaseModel):

&#x20;   status: str = "pending"  # pending / completed

&#x20;   limit: int = 10

def register\_oa\_tools(mcp):

&#x20;   @mcp.tool()

&#x20;   def oa\_get\_my\_approvals(ctx: Context, query: ApprovalQuery):

&#x20;       """获取我的 OA 审批列表"""

&#x20;       try:

&#x20;           return oa\_client.get\_approvals(

&#x20;               status=query.status,

&#x20;               limit=query.limit

&#x20;           )

&#x20;       except Exception as e:

&#x20;           return {"error": str(e)}
```

## 4. CRM Tool 同理



```
@mcp.tool()

def crm\_search\_customer(ctx: Context, name: str):

&#x20;   """根据客户名称搜索 CRM 客户"""

&#x20;   return crm\_client.search(name=name)
```



***

# 七、Agent 调用逻辑（给模型的提示词规则）

你可以直接写在 Agent System Prompt 里：



1. 用户提到**审批、请假、考勤、流程** → 调用 OA Tools

2. 用户提到**客户、线索、商机、跟进、销售** → 调用 CRM Tools

3. 需要分页时自动使用 `limit`/`offset`

4. 结果超过 10 条自动提示 “是否加载更多”

5. 写操作必须**二次确认**

6. 敏感信息脱敏展示



***

# 八、MCP 最佳实践（你必须遵守）



1. **Tool 命名**：`系统_操作_对象`，如 `oa_get_approval`

2. **描述必须详细**：Agent 靠描述理解功能

3. **参数必须强校验**：Pydantic / Zod

4. **返回统一结构**



```
{

&#x20; "success": true,

&#x20; "data": \[],

&#x20; "pagination": {},

&#x20; "error": null

}
```



1. 分页用 `limit` / `offset` 或 `page` / `size`

2. 错误不抛异常，统一返回 JSON

3. 生产环境使用 HTTP transport，不要 stdio



***

# 九、我可以继续帮你生成

你只要告诉我方向，我能直接输出完整可运行代码：



1. 完整 OA + CRM 的 MCP Server 全套代码

2. 你的 OA/CRM 接口文档 → 自动生成 Tool

3. Agent 对接提示词（SOP）

4. Dockerfile + 部署脚本

5. 评估用例（按 MCP Evaluation Guide）

你需要我直接**生成完整可运行的 MCP 项目代码**吗？

> （注：文档部分内容可能由 AI 生成）