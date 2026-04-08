# 打造高质量 MCP 服务器指南：助力大语言模型与外部服务交互

# 打造高质量MCP（模型上下文协议）服务器指南：助力大语言模型通过精心设计的工具与外部服务交互。适用于使用Python（FastMCP）或Node/TypeScript（MCP SDK）构建MCP服务器以集成外部API或服务的场景。

# MCP服务器开发指南

## 概述

打造MCP（模型上下文协议）服务器，使大语言模型能够通过精心设计的工具与外部服务交互。MCP服务器的质量优劣，取决于其能否有效支撑大语言模型完成真实场景任务。

---

# 开发流程

## 🚀 整体工作流程

打造高质量MCP服务器主要分为四个阶段：

### 第一阶段：深度调研与规划

#### 1.1 理解现代MCP设计理念

**API覆盖度与工作流工具：**

在全面的API端点覆盖与专用工作流工具之间做好平衡。针对特定任务，工作流工具使用更为便捷；而全面的API覆盖则能为智能体提供灵活组合操作的能力。不同客户端的性能表现存在差异——部分客户端可通过代码执行组合基础工具实现更佳效果，另一些客户端则更适配高阶工作流。若存在不确定情况，优先保障全面的API覆盖。

**工具命名与可发现性：**

清晰、表意明确的工具名称可帮助智能体快速找到所需工具。采用统一前缀（如`github_create_issue`、`github_list_repos`）与动作导向的命名方式。

**上下文管理：**

简洁的工具说明、结果筛选与分页能力，能为智能体提供更好的使用体验。设计工具时应返回聚焦且相关的数据。部分客户端支持代码执行，可帮助智能体高效筛选与处理数据。

**可执行的错误提示：**

错误信息需附带具体解决方案建议与后续操作指引，为智能体提供明确方向。

#### 1.2 研读MCP协议文档

**查阅MCP规范：**

先通过网站地图查找相关页面：`https://modelcontextprotocol.io/sitemap.xml`

再通过添加`.md`后缀获取对应Markdown格式页面（例如`https://modelcontextprotocol.io/specification/draft.md`）。

核心必读页面：

- 规范概述与架构

- 传输机制（流式HTTP、标准输入输出）

- 工具、资源与提示词定义

#### 1.3 研读框架文档

**推荐技术栈：**

- **语言**：TypeScript（SDK支持完善，在MCPB等多种执行环境中兼容性优异；同时AI模型擅长生成TypeScript代码，得益于其广泛应用、静态类型特性与优质的代码检查工具）

- **传输方式**：远程服务器使用流式HTTP，采用无状态JSON（相比有状态会话与流式响应，更易扩展与维护）；本地服务器使用标准输入输出。

**查阅框架文档：**

- **MCP最佳实践**：[📋 查看最佳实践](sslocal://flow/file_open?url=.%2Freference%2Fmcp_best_practices.md&flow_extra=eyJsaW5rX3R5cGUiOiJjb2RlX2ludGVycHJldGVyIn0=)——核心准则

**TypeScript（推荐）相关：**

- **TypeScript SDK**：通过WebFetch加载`https://raw.githubusercontent.com/modelcontextprotocol/typescript-sdk/main/README.md`

- [⚡ TypeScript开发指南](sslocal://flow/file_open?url=.%2Freference%2Fnode_mcp_server.md&flow_extra=eyJsaW5rX3R5cGUiOiJjb2RlX2ludGVycHJldGVyIn0=)——TypeScript开发模式与示例

**Python相关：**

- **Python SDK**：通过WebFetch加载`https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/main/README.md`

- [🐍 Python开发指南](sslocal://flow/file_open?url=.%2Freference%2Fpython_mcp_server.md&flow_extra=eyJsaW5rX3R5cGUiOiJjb2RlX2ludGVycHJldGVyIn0=)——Python开发模式与示例

#### 1.4 规划实现方案

**理解目标API：**

查阅服务的API文档，明确核心端点、鉴权要求与数据模型。可按需使用网络搜索与WebFetch工具。

**工具选型：**

优先保障全面的API覆盖。列出待实现的端点，从最常用的操作开始开发。

---

### 第二阶段：代码实现

#### 2.1 搭建项目结构

参考对应语言的开发指南完成项目初始化：

- [⚡ TypeScript开发指南](sslocal://flow/file_open?url=.%2Freference%2Fnode_mcp_server.md&flow_extra=eyJsaW5rX3R5cGUiOiJjb2RlX2ludGVycHJldGVyIn0=)——项目结构、package.json、tsconfig.json配置

- [🐍 Python开发指南](sslocal://flow/file_open?url=.%2Freference%2Fpython_mcp_server.md&flow_extra=eyJsaW5rX3R5cGUiOiJjb2RlX2ludGVycHJldGVyIn0=)——模块组织、依赖管理

#### 2.2 实现核心基础模块

创建通用工具模块：

- 带鉴权功能的API客户端

- 错误处理工具函数

- 响应格式封装（JSON/Markdown）

- 分页支持模块

#### 2.3 实现工具功能

针对每个工具：

**输入 schema：**

- TypeScript使用Zod，Python使用Pydantic

- 加入约束条件与清晰说明

- 在字段描述中添加示例

**输出 schema：**

- 尽可能为结构化数据定义`outputSchema`

- 工具响应中使用`structuredContent`（TypeScript SDK特性）

- 便于客户端理解与处理工具输出结果

**工具说明：**

- 功能简洁概述

- 参数说明

- 返回值类型schema

**实现逻辑：**

- 输入输出操作使用异步async/await

- 完善的错误处理，返回可执行提示

- 按需支持分页功能

- 使用新版SDK时，同时返回文本内容与结构化数据

**注解标记：**

- `readOnlyHint`：true/false

- `destructiveHint`：true/false

- `idempotentHint`：true/false

- `openWorldHint`：true/false

---

### 第三阶段：审核与测试

#### 3.1 代码质量检查

检查项包括：

- 无重复代码（遵循DRY原则）

- 统一的错误处理逻辑

- 完整的类型覆盖

- 清晰的工具说明

#### 3.2 构建与测试

**TypeScript：**

- 执行`npm run build`验证编译

- 使用MCP Inspector测试：`npx @modelcontextprotocol/inspector`

**Python：**

- 语法检查：`python -m py_compile your_server.py`

- 使用MCP Inspector测试

详细测试方法与质量检查清单，参考对应语言开发指南。

---

### 第四阶段：编写评估用例

MCP服务器实现完成后，编写完整的评估用例以验证其实际效果。

**加载 [✅ 评估指南](sslocal://flow/file_open?url=.%2Freference%2Fevaluation.md&flow_extra=eyJsaW5rX3R5cGUiOiJjb2RlX2ludGVycHJldGVyIn0=) 获取完整评估规范。**

#### 4.1 理解评估目的

通过评估测试大语言模型能否有效使用该MCP服务器，解答真实、复杂的问题。

#### 4.2 编写10道评估题目

按照评估指南中的流程编写有效评估题目：

1. **工具检查**：列出可用工具并理解其功能

2. **内容探索**：通过只读操作探查可用数据

3. **题目生成**：编写10道复杂、贴近真实场景的问题

4. **答案验证**：自行解答每道题并核对答案

#### 4.3 评估题目要求

确保每道题目满足：

- **独立性**：不依赖其他题目

- **只读性**：仅需执行非破坏性操作

- **复杂性**：需多次调用工具并深度探索数据

- **真实性**：基于人类实际关注的使用场景

- **可验证性**：答案唯一且清晰，可通过字符串比对验证

- **稳定性**：答案不会随时间变化

#### 4.4 输出格式

按以下结构创建XML文件：

```XML

<evaluation>
  <qa_pair>
    <question>查找有关以动物为代号的AI模型发布的讨论。其中一个模型需要特定的安全标识，格式为ASL-X。该以斑点野猫命名的模型对应的X数值是多少？</question>
    3
  </qa_pair>
<!-- 更多问答对…… -->
</evaluation>
```

---

# 参考文件

## 📚 文档库

开发过程中可按需加载以下资源：

### 核心MCP文档（优先加载）

- **MCP协议**：先从网站地图`https://modelcontextprotocol.io/sitemap.xml`开始，再加载带`.md`后缀的具体页面

- [📋 MCP最佳实践](sslocal://flow/file_open?url=.%2Freference%2Fmcp_best_practices.md&flow_extra=eyJsaW5rX3R5cGUiOiJjb2RlX2ludGVycHJldGVyIn0=)——通用MCP准则，包含：

    - 服务器与工具命名规范

    - 响应格式准则（JSON与Markdown对比）

    - 分页最佳实践

    - 传输方式选择（流式HTTP vs 标准输入输出）

    - 安全与错误处理标准

### SDK文档（第一/二阶段加载）

- **Python SDK**：从`https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/main/README.md`加载

- **TypeScript SDK**：从`https://raw.githubusercontent.com/modelcontextprotocol/typescript-sdk/main/README.md`加载

### 语言专属实现指南（第二阶段加载）

- [🐍 Python实现指南](sslocal://flow/file_open?url=.%2Freference%2Fpython_mcp_server.md&flow_extra=eyJsaW5rX3R5cGUiOiJjb2RlX2ludGVycHJldGVyIn0=)——完整Python/FastMCP开发指南，包含：

    - 服务器初始化模式

    - Pydantic模型示例

    - 通过`@mcp.tool`注册工具

    - 完整可运行示例

    - 质量检查清单

- [⚡ TypeScript实现指南](sslocal://flow/file_open?url=.%2Freference%2Fnode_mcp_server.md&flow_extra=eyJsaW5rX3R5cGUiOiJjb2RlX2ludGVycHJldGVyIn0=)——完整TypeScript开发指南，包含：

    - 项目结构

    - Zod schema编写模式

    - 通过`server.registerTool`注册工具

    - 完整可运行示例

    - 质量检查清单

### 评估指南（第四阶段加载）

- [✅ 评估指南](sslocal://flow/file_open?url=.%2Freference%2Fevaluation.md&flow_extra=eyJsaW5rX3R5cGUiOiJjb2RlX2ludGVycHJldGVyIn0=)——完整评估用例编写指南，包含：

    - 题目编写规范

    - 答案验证策略

    - XML格式规范

    - 题目与答案示例

    - 使用提供的脚本运行评估
> （注：文档部分内容可能由 AI 生成）