# 致远V5 REST接口文档

**版本**：V1.0  
**更新日期**：2026-04-09  
**维护人**：Admin  

---

## 目录

- [1. 通用说明](#1-通用说明)
  - [1.1 基础信息](#11-基础信息)
  - [1.2 认证方式](#12-认证方式)
  - [1.3 响应格式](#13-响应格式)
- [2. 认证接口](#2-认证接口)
  - [2.1 获取Token（POST）](#21-获取tokenpost)
  - [2.2 获取Token（GET）](#22-获取tokenget)
- [3. 组织模型管理](#3-组织模型管理)
  - [3.1 部门对象属性](#31-部门对象属性)
  - [3.2 按部门ID获取部门信息](#32-按部门id获取部门信息)
  - [3.3 获取指定单位的所有部门](#33-获取指定单位的所有部门)
  - [3.4 获取指定部门的子部门](#34-获取指定部门的子部门)
- [附录A：接口变更记录](#附录a接口变更记录)

---

## 1. 通用说明

### 1.1 基础信息

| 项目 | 说明 |
|------|------|
| 基础URL | `http://ip:port/seeyon/rest` |
| 协议 | HTTP/1.1 |
| 数据格式 | JSON |
| 字符编码 | UTF-8 |

### 1.2 认证方式

所有REST接口调用前需先获取Token，Token获取成功后，在后续请求的Header中携带Token即可。

**REST账号信息**：

| 账号 | 密码 |
|------|------|
| `openclaw_rest` | `a62d1f57-03ba-4ba0-8e85-809df1ebeea6` |

> **说明**：平台提供GET和POST两种方式获取Token，由开发自行选择。

### 1.3 响应格式

**成功响应**：
```json
{
  "code": 0,
  "message": "success",
  "data": {}
}
```

**错误响应**：
```json
{
  "code": 1001,
  "message": "参数错误",
  "data": null
}
```

---

## 2. 认证接口

### 2.1 获取Token（POST）

基于POST方式获取认证Token。

**接口地址**：
```
POST http://127.0.0.1/seeyon/rest/token
```

**请求头**：
| 参数 | 值 |
|------|------|
| Host | 127.0.0.1 |
| Accept | application/json |
| Content-Type | application/json |

**请求参数**：
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| userName | string | 是 | REST帐号 |
| password | string | 是 | REST密码 |
| memberId | long | 否 | 用户的ID |
| loginName | string | 否 | 用户的登录名 |
| memberCode | string | 否 | 用户的人员编码 |
| userAgentFrom | string | 否 | 终端来源，如pc、weixin、iphone |

> **注意**：`memberId`、`loginName`、`memberCode` 三个参数任选其一即可。

**请求示例**：
```json
{
  "userName": "rest",
  "password": "123456"
}
```

**响应示例**：
```json
{
  "code": 0,
  "message": "success",
  "data": "xxx-xxx-xxx-token-xxx"
}
```

**错误码**：
| 状态码 | 说明 |
|--------|------|
| 0 | 成功 |
| 1001 | 参数错误 |
| 2001 | 未授权 |

---

### 2.2 获取Token（GET）

基于GET方式获取认证Token。

**接口地址**：
```
GET http://127.0.0.1/seeyon/rest/token/{userName}/{password}
```

**请求头**：
| 参数 | 值 |
|------|------|
| Host | 127.0.0.1 |
| Accept | application/json |
| Content-Type | application/json |

**路径参数**：
| 参数名 | 必填 | 说明 |
|--------|------|------|
| userName | 是 | REST帐号 |
| password | 是 | REST密码 |

**查询参数**（可选）：
| 参数名 | 必填 | 说明 |
|--------|------|------|
| memberId | 否 | 用户的ID |
| loginName | 否 | 用户的登录名 |
| memberCode | 否 | 用户的人员编码 |
| userAgentFrom | 否 | 终端来源 |

**请求示例**：
```
GET http://127.0.0.1/seeyon/rest/token/rest/123456
```

**响应示例**：
```json
{
  "code": 0,
  "message": "success",
  "data": "xxx-xxx-xxx-token-xxx"
}
```

> **注意**：GET请求若想返回JSON格式需带上返回类型参数 `Content-Type: application/json`，否则可能随机返回string格式的token。

---

## 3. 组织模型管理

### 3.1 部门对象属性

#### 3.1.1 部门对象属性说明

| 参数 | 说明 |
|------|------|
| orgAccountId | 所属单位ID |
| id | ID |
| name | 部门名称 |
| code | 部门代码 |
| sortId | 排序号 |
| shortName | 单位简称（只对单位有效） |
| createTime | 创建时间 |
| updateTime | 修改时间 |
| isDeleted | 是否删除 |
| enabled | 是否启用 |
| status | 状态（1正常 2停用） |
| description | 描述 |
| path | 路径 |
| secondName | 外文名称（保留字段，对部门无效） |
| isInternal | 是否是内部机构 |
| isGroup | 是否是集团 |
| levelScope | 范围控制（只对单位有效） |
| type | 类型（Department） |
| fax | 传真（只对单位有效） |
| unitMail | 邮件（只对单位有效） |
| address | 地址（只对单位有效） |
| chiefLeader | 负责人（只对单位有效） |
| zipCode | 邮编（只对单位有效） |
| telephone | 电话（只对单位有效） |
| superior | 上级部门ID，一级部门则为所属单位ID |
| sortIdType | 排序类型 |
| isCanAccess | 是否允许访问 |
| entityType | 实体类型（Department） |
| valid | 是否合法 |
| parentPath | 父部门的路径 |

---

### 3.2 按部门ID获取部门信息

根据部门ID获取部门的详细信息。

**接口地址**：
```
GET http://ip:port/seeyon/rest/orgDepartment/{id}
```

**请求参数**：
| 参数名 | 位置 | 必填 | 说明 |
|--------|------|------|------|
| id | path | 是 | 部门ID |

**请求示例**：
```
GET http://127.0.0.1/seeyon/rest/orgDepartment/123
```

**响应示例**：
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 123,
    "name": "研发部",
    "code": "RD001",
    "orgAccountId": 100,
    "superior": 50,
    "status": 1,
    "enabled": true,
    "createTime": "2024-01-01 10:00:00",
    "updateTime": "2024-01-01 10:00:00"
  }
}
```

---

### 3.3 获取指定单位的所有部门

获取某个单位下的所有部门列表。

**接口地址**：
```
GET http://ip:port/seeyon/rest/orgDepartments/{accountId}
```

**请求参数**：
| 参数名 | 位置 | 必填 | 说明 |
|--------|------|------|------|
| accountId | path | 是 | 单位ID |

**请求示例**：
```
GET http://127.0.0.1/seeyon/rest/orgDepartments/100
```

**响应示例**：
```json
{
  "code": 0,
  "message": "success",
  "data": [
    {
      "id": 1,
      "name": "研发部",
      "code": "RD001",
      "orgAccountId": 100,
      "superior": 100
    },
    {
      "id": 2,
      "name": "市场部",
      "code": "MK001",
      "orgAccountId": 100,
      "superior": 100
    }
  ]
}
```

---

### 3.4 获取指定部门的子部门

获取指定部门下的所有子部门，支持分页。

**接口地址**：
```
GET http://ip:port/seeyon/rest/orgDepartments/children/{parentId}
```

**请求参数**：
| 参数名 | 位置 | 必填 | 说明 |
|--------|------|------|------|
| parentId | path | 是 | 部门ID |
| firstLayer | query | 否 | true=只显示直属子部门；false=包含所有层级子部门 |
| pageNo | query | 是 | 页号（第几页） |
| pageSize | query | 是 | 每页显示条数 |

**请求示例**：
```
GET http://127.0.0.1/seeyon/rest/orgDepartments/children/100?firstLayer=false&pageNo=1&pageSize=20
```

**响应示例**：
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "total": 50,
    "page": 1,
    "pageSize": 20,
    "list": [
      {
        "id": 101,
        "name": "研发一组",
        "code": "RD001-01",
        "parentId": 100,
        "orgAccountId": 100
      },
      {
        "id": 102,
        "name": "研发二组",
        "code": "RD001-02",
        "parentId": 100,
        "orgAccountId": 100
      }
    ]
  }
}
```

---

## 附录A：接口变更记录

| 版本 | 日期 | 变更内容 | 变更人 |
|------|------|----------|--------|
| V1.0 | 2026-04-09 | 初始版本：认证接口 + 组织模型管理（部门） | Admin |

---

## 可扩展性说明

本文档采用模块化结构，后续新增接口时可按以下方式扩展：

### 新增模块

在目录和正文中添加新章节，例如：
```markdown
## 4. 用户管理

### 4.1 获取用户信息
...
```

### 新增接口

在对应模块下添加新的接口文档，格式保持一致：
```markdown
#### X.X 接口名称

**接口地址**：...
**请求参数**：...
**响应示例**：...
```

### 版本更新

在「接口变更记录」中追加变更内容，保持版本号更新。