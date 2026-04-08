from typing import Optional, Any
import requests
from config import settings
from utils.logger import logger
from utils.error_handler import error_response, success_response, build_pagination
from utils.auth import mask_sensitive


class OAClient:
    def __init__(self):
        self.base_url = settings.OA_BASE_URL
        self.api_key = settings.OA_API_KEY
        self.timeout = settings.OA_TIMEOUT

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def _request(
        self, method: str, path: str, params: Optional[dict] = None, json_data: Optional[dict] = None
    ) -> dict:
        url = f"{self.base_url}{path}"
        try:
            logger.info(f"OA API Request: {method} {url}")
            response = requests.request(
                method=method,
                url=url,
                headers=self._headers(),
                params=params,
                json=json_data,
                timeout=self.timeout,
            )
            response.raise_for_status()
            result = response.json()
            return result
        except requests.exceptions.Timeout:
            return error_response(
                error="OA系统请求超时",
                suggestion="请稍后重试，或检查OA系统是否正常运行",
                code="TIMEOUT",
            )
        except requests.exceptions.ConnectionError:
            return error_response(
                error="无法连接OA系统",
                suggestion="请检查OA系统地址配置是否正确，网络是否通畅",
                code="CONNECTION_ERROR",
            )
        except requests.exceptions.HTTPError as e:
            status_code = e.response.status_code if e.response else 0
            if status_code == 401:
                return error_response(
                    error="OA系统认证失败",
                    suggestion="请检查OA API Key是否正确",
                    code="AUTH_FAILED",
                )
            elif status_code == 403:
                return error_response(
                    error="无权限访问该OA接口",
                    suggestion="请联系管理员开通相应权限",
                    code="FORBIDDEN",
                )
            elif status_code == 404:
                return error_response(
                    error="OA接口不存在",
                    suggestion="请检查请求路径是否正确",
                    code="NOT_FOUND",
                )
            else:
                return error_response(
                    error=f"OA系统返回错误: HTTP {status_code}",
                    suggestion=f"请检查请求参数是否正确，或联系管理员。状态码: {status_code}",
                    code="HTTP_ERROR",
                )
        except Exception as e:
            return error_response(
                error=f"OA系统请求异常: {str(e)}",
                suggestion="请联系管理员排查问题",
                code="UNKNOWN_ERROR",
            )

    def get_approvals(self, status: str = "pending", limit: int = 10, offset: int = 0) -> dict:
        result = self._request(
            method="GET",
            path="/approvals",
            params={"status": status, "limit": limit, "offset": offset},
        )
        if isinstance(result, dict) and not result.get("success", True):
            return result

        items = result.get("data", result.get("items", []))
        total = result.get("total", len(items))
        masked_items = [mask_sensitive(item) if isinstance(item, dict) else item for item in items]

        return success_response(
            data=masked_items,
            pagination=build_pagination(total, limit, offset),
        )

    def start_approval(
        self, template_id: str, title: str, reason: str, approver_ids: list
    ) -> dict:
        result = self._request(
            method="POST",
            path="/approvals",
            json_data={
                "template_id": template_id,
                "title": title,
                "reason": reason,
                "approver_ids": approver_ids,
            },
        )
        if isinstance(result, dict) and result.get("success") is False:
            return result

        return success_response(data=result.get("data", result))

    def get_user_info(self, user_id: Optional[str] = None, name: Optional[str] = None) -> dict:
        params = {}
        if user_id:
            params["user_id"] = user_id
        if name:
            params["name"] = name

        result = self._request(method="GET", path="/users", params=params)
        if isinstance(result, dict) and result.get("success") is False:
            return result

        data = result.get("data", result)
        if isinstance(data, dict):
            data = mask_sensitive(data)
        elif isinstance(data, list):
            data = [mask_sensitive(item) if isinstance(item, dict) else item for item in data]

        return success_response(data=data)

    def get_department(self, parent_id: Optional[str] = None, include_children: bool = False) -> dict:
        params = {"include_children": include_children}
        if parent_id:
            params["parent_id"] = parent_id

        result = self._request(method="GET", path="/departments", params=params)
        if isinstance(result, dict) and result.get("success") is False:
            return result

        return success_response(data=result.get("data", result))
