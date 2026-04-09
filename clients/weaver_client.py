from typing import Optional, Any
import requests
from config import settings
from utils.logger import logger
from utils.error_handler import error_response, success_response
from utils.auth import mask_sensitive


class WeaverClient:
    _instance = None
    _token: Optional[str] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        self.base_url = settings.WEAVER_BASE_URL
        self.username = settings.WEAVER_USERNAME
        self.password = settings.WEAVER_PASSWORD
        self.login_name = settings.WEAVER_LOGIN_NAME
        self.account_id = settings.WEAVER_ACCOUNT_ID
        self.timeout = settings.WEAVER_TIMEOUT
        self._token = None

    def _get_token(self) -> Optional[str]:
        if self._token:
            return self._token

        url = f"{self.base_url}/token"
        try:
            logger.info(f"Weaver API: Getting token from {url}")
            response = requests.post(
                url=url,
                headers={
                    "Accept": "application/json",
                    "Content-Type": "application/json",
                },
                json={
                    "userName": self.username,
                    "password": self.password,
                    "loginName": self.login_name,
                },
                timeout=self.timeout,
            )
            response.raise_for_status()

            result = response.json()
            token = result.get("id")
            if token:
                self._token = token
                logger.info("Weaver API: Token obtained successfully")
                return self._token
            else:
                logger.error("Weaver API: Failed to get token - no 'id' field in response")
                return None

        except requests.exceptions.Timeout:
            logger.error("Weaver API: Token request timeout")
            return None
        except requests.exceptions.ConnectionError:
            logger.error("Weaver API: Connection error when getting token")
            return None
        except Exception as e:
            logger.error(f"Weaver API: Error getting token - {str(e)}")
            return None

    def _headers(self) -> dict:
        token = self._get_token()
        return {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "token": token if token else "",
        }

    def _convert_response(self, result: any) -> dict:
        if not result:
            logger.error(f"Invalid response format: {type(result)}, content: {result}")
            return error_response(
                error="致远系统返回格式异常",
                suggestion="请联系管理员检查致远系统配置",
                code="RESPONSE_FORMAT_ERROR",
            )
        
        logger.debug(f"Response data: {result}")
        
        # 检查是否直接返回了列表
        if isinstance(result, list):
            return success_response(data=result)
        
        # 检查是否为字典
        if not isinstance(result, dict):
            logger.error(f"Invalid response format: {type(result)}, content: {result}")
            return error_response(
                error="致远系统返回格式异常",
                suggestion="请联系管理员检查致远系统配置",
                code="RESPONSE_FORMAT_ERROR",
            )
        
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
            return error_response(
                error=message or f"致远系统返回错误，错误码: {code}",
                suggestion="请检查请求参数是否正确，或联系管理员",
                code=f"WEAVER_{code}",
            )

    def _request(
        self, method: str, path: str, params: Optional[dict] = None, json_data: Optional[dict] = None
    ) -> dict:
        url = f"{self.base_url}{path}"
        try:
            logger.info(f"Weaver API Request: {method} {url}")
            
            # 准备请求参数，添加 token 到查询参数
            request_params = params.copy() if params else {}
            token = self._get_token()
            if token:
                request_params["token"] = token
            
            response = requests.request(
                method=method,
                url=url,
                headers=self._headers(),
                params=request_params,
                json=json_data,
                timeout=self.timeout,
            )
            response.raise_for_status()
            
            # 检查响应内容类型
            content_type = response.headers.get('Content-Type', '')
            logger.info(f"Response Content-Type: {content_type}")
            
            # 尝试解析JSON
            try:
                result = response.json()
                logger.debug(f"Response JSON: {result}")
                return self._convert_response(result)
            except ValueError:
                # 非JSON响应
                content = response.text[:500]  # 截取部分内容
                logger.error(f"Non-JSON response: {content}")
                return error_response(
                    error="致远系统返回非JSON格式响应",
                    suggestion="请联系管理员检查致远系统配置",
                    code="NON_JSON_RESPONSE",
                )
        except requests.exceptions.Timeout:
            return error_response(
                error="致远系统请求超时",
                suggestion="请稍后重试，或检查致远系统是否正常运行",
                code="TIMEOUT",
            )
        except requests.exceptions.ConnectionError:
            return error_response(
                error="无法连接致远系统",
                suggestion="请检查致远系统地址配置是否正确，网络是否通畅",
                code="CONNECTION_ERROR",
            )
        except requests.exceptions.HTTPError as e:
            status_code = e.response.status_code if e.response else 0
            if status_code == 401:
                self._token = None
                return error_response(
                    error="致远系统认证失败，Token已过期或无效",
                    suggestion="请检查致远REST账号密码是否正确",
                    code="AUTH_FAILED",
                )
            elif status_code == 403:
                return error_response(
                    error="无权限访问该致远接口",
                    suggestion="请联系管理员开通相应权限",
                    code="FORBIDDEN",
                )
            elif status_code == 404:
                return error_response(
                    error="致远接口不存在",
                    suggestion="请检查请求路径是否正确",
                    code="NOT_FOUND",
                )
            else:
                return error_response(
                    error=f"致远系统返回错误: HTTP {status_code}",
                    suggestion=f"请检查请求参数是否正确，或联系管理员。状态码: {status_code}",
                    code="HTTP_ERROR",
                )
        except Exception as e:
            return error_response(
                error=f"致远系统请求异常: {str(e)}",
                suggestion="请联系管理员排查问题",
                code="UNKNOWN_ERROR",
            )

    def get_department_by_id(self, department_id: int) -> dict:
        """根据部门ID获取部门详细信息

        HTTP接口: GET /seeyon/rest/orgDepartments/{accountId}
        """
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
                    return error_response(
                        error=f"未找到ID为 {department_id} 的部门",
                        suggestion="请检查部门ID是否正确",
                        code="DEPARTMENT_NOT_FOUND",
                    )
            elif isinstance(data, dict):
                result["data"] = mask_sensitive(data)
        return result
