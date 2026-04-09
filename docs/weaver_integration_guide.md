# 致远V5接口集成经验总结

## 问题分析

### 1. 认证方式问题
- **问题**：致远 V5 系统的 Token 认证需要通过查询参数传递，而不是 header
- **现象**：使用 header 传递 Token 时返回认证失败错误
- **解决方案**：修改代码在请求时将 Token 添加到查询参数中

### 2. 接口路径错误
- **问题**：正确的接口路径是 `/orgDepartments/{accountId}`，而不是 `/orgDepartment/{id}`
- **现象**：使用错误路径时返回 404 或格式异常错误
- **解决方案**：修正接口路径，使用单位 ID 作为路径参数

### 3. 响应格式不标准
- **问题**：致远系统直接返回部门列表，而不是标准的 JSON 格式（包含 code、message 字段）
- **现象**：系统无法正确解析响应数据，返回格式异常错误
- **解决方案**：增强 `_convert_response` 方法，支持处理直接返回列表的情况

### 4. 部门 ID 问题
- **问题**：使用了不存在的部门 ID 进行测试
- **现象**：测试失败，无法找到指定部门
- **解决方案**：使用实际存在的部门 ID 进行测试

### 5. 配置缺失
- **问题**：缺少单位 ID（accountId）配置
- **现象**：接口调用失败，返回单位相关错误
- **解决方案**：在配置文件中添加 `WEAVER_ACCOUNT_ID` 配置项

## 技术实现

### 1. Token 认证流程
```python
# 1. POST /token 获取 Token
def _get_token(self) -> Optional[str]:
    if self._token:
        return self._token
    # POST 请求获取 Token...

# 2. 通过查询参数传递 Token
def _request(self, method: str, path: str, params: Optional[dict] = None, json_data: Optional[dict] = None) -> dict:
    # 准备请求参数，添加 token 到查询参数
    request_params = params.copy() if params else {}
    token = self._get_token()
    if token:
        request_params["token"] = token
    # 发送请求...
```

### 2. 响应处理逻辑
```python
def _convert_response(self, result: any) -> dict:
    if not result:
        return error_response(...)
    
    # 检查是否直接返回了列表
    if isinstance(result, list):
        return success_response(data=result)
    
    # 检查是否为字典
    if not isinstance(result, dict):
        return error_response(...)
    
    # 检查是否有 data 字段
    data = result.get("data")
    if data is not None:
        return success_response(data=data)
    
    # 检查是否有 code 字段
    code = result.get("code")
    message = result.get("message", "")
    
    if code == 0:
        return success_response(data=result)
    else:
        return error_response(...)
```

### 3. 部门数据过滤
```python
def get_department_by_id(self, department_id: int) -> dict:
    result = self._request(method="GET", path=f"/orgDepartments/{self.account_id}")
    if result.get("success"):
        data = result.get("data")
        if isinstance(data, list):
            # 如果返回的是列表，尝试根据 department_id 过滤
            filtered_data = [dept for dept in data if dept.get("id") == department_id]
            if filtered_data:
                result["data"] = filtered_data[0]
                result["data"] = mask_sensitive(result["data"])
            else:
                # 未找到指定部门
                return error_response(...)
        elif isinstance(data, dict):
            result["data"] = mask_sensitive(data)
    return result
```

## 配置信息

| 配置项 | 值 | 说明 |
|--------|-----|------|
| `WEAVER_BASE_URL` | `http://182.40.102.180:81/seeyon/rest` | 致远系统地址 |
| `WEAVER_USERNAME` | `openclaw_rest` | REST 账号 |
| `WEAVER_PASSWORD` | `a62d1f57-03ba-4ba0-8e85-809df1ebeea6` | REST 密码 |
| `WEAVER_LOGIN_NAME` | `bdgl` | 登录名 |
| `WEAVER_ACCOUNT_ID` | `670869647114347` | 单位 ID |
| `WEAVER_TIMEOUT` | `30` | 超时时间（秒） |

## 测试结果

| 测试场景 | 部门ID | 结果 |
|----------|--------|------|
| 存在的部门 | 9072522218380871047 | ✅ 成功 |
| 存在的部门 | -7445342341331663784 | ✅ 成功 |
| 不存在的部门 | 999999999999999 | ❌ 失败（未找到部门） |

## 避免措施

1. **接口路径验证**：仔细核对官方文档中的接口路径，注意路径参数的含义
2. **认证方式确认**：确认认证方式（header、查询参数、请求体），测试认证接口
3. **响应格式处理**：先测试接口，了解实际响应格式，编写灵活的响应处理逻辑
4. **配置信息完整**：检查所有必需的配置项，为配置项设置合理的默认值
5. **错误处理全面**：捕获所有可能的异常，提供清晰的错误信息和建议
6. **数据处理逻辑**：检查返回数据的实际结构，编写通用的数据处理逻辑
7. **测试用例设计**：使用实际存在的测试数据，设计边界情况的测试用例

## 接口使用方式

**MCP工具调用**：
```python
weaver_get_department_by_id(department_id=9072522218380871047)
```

**返回格式**：
```json
{
  "success": true,
  "data": {
    "id": 9072522218380871047,
    "name": "技术部",
    "wholeName": "技术部",
    "orgAccountName": "北京华戍科技有限公司",
    // 其他字段...
  },
  "pagination": null,
  "error": null
}
```

## 总结

通过正确的接口路径、认证方式和响应处理，成功实现了致远 V5 部门接口的集成。在开发过程中，需要仔细核对接口文档，测试各种边界情况，确保系统的稳定性和可靠性。