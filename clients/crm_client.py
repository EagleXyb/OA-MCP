from typing import Optional
import requests
from config import settings
from utils.logger import logger
from utils.error_handler import error_response, success_response, build_pagination
from utils.auth import mask_sensitive


class CRMClient:
    def __init__(self):
        self.base_url = settings.CRM_BASE_URL
        self.api_key = settings.CRM_API_KEY
        self.timeout = settings.CRM_TIMEOUT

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
            logger.info(f"CRM API Request: {method} {url}")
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
                error="CRM系统请求超时",
                suggestion="请稍后重试，或检查CRM系统是否正常运行",
                code="TIMEOUT",
            )
        except requests.exceptions.ConnectionError:
            return error_response(
                error="无法连接CRM系统",
                suggestion="请检查CRM系统地址配置是否正确，网络是否通畅",
                code="CONNECTION_ERROR",
            )
        except requests.exceptions.HTTPError as e:
            status_code = e.response.status_code if e.response else 0
            if status_code == 401:
                return error_response(
                    error="CRM系统认证失败",
                    suggestion="请检查CRM API Key是否正确",
                    code="AUTH_FAILED",
                )
            elif status_code == 403:
                return error_response(
                    error="无权限访问该CRM接口",
                    suggestion="请联系管理员开通相应权限",
                    code="FORBIDDEN",
                )
            elif status_code == 404:
                return error_response(
                    error="CRM接口不存在",
                    suggestion="请检查请求路径是否正确",
                    code="NOT_FOUND",
                )
            else:
                return error_response(
                    error=f"CRM系统返回错误: HTTP {status_code}",
                    suggestion=f"请检查请求参数是否正确，或联系管理员。状态码: {status_code}",
                    code="HTTP_ERROR",
                )
        except Exception as e:
            return error_response(
                error=f"CRM系统请求异常: {str(e)}",
                suggestion="请联系管理员排查问题",
                code="UNKNOWN_ERROR",
            )

    def search_customer(
        self,
        name: Optional[str] = None,
        industry: Optional[str] = None,
        level: Optional[str] = None,
        limit: int = 10,
        offset: int = 0,
    ) -> dict:
        params = {"limit": limit, "offset": offset}
        if name:
            params["name"] = name
        if industry:
            params["industry"] = industry
        if level:
            params["level"] = level

        result = self._request(method="GET", path="/customers", params=params)
        if isinstance(result, dict) and result.get("success") is False:
            return result

        items = result.get("data", result.get("items", []))
        total = result.get("total", len(items))
        masked_items = [mask_sensitive(item) if isinstance(item, dict) else item for item in items]

        return success_response(
            data=masked_items,
            pagination=build_pagination(total, limit, offset),
        )

    def get_customer_detail(self, customer_id: str) -> dict:
        result = self._request(method="GET", path=f"/customers/{customer_id}")
        if isinstance(result, dict) and result.get("success") is False:
            return result

        data = result.get("data", result)
        if isinstance(data, dict):
            data = mask_sensitive(data)

        return success_response(data=data)

    def create_follow_record(
        self,
        customer_id: str,
        content: str,
        follow_type: str = "visit",
        next_follow_date: Optional[str] = None,
    ) -> dict:
        json_data = {
            "customer_id": customer_id,
            "content": content,
            "follow_type": follow_type,
        }
        if next_follow_date:
            json_data["next_follow_date"] = next_follow_date

        result = self._request(method="POST", path="/follow-records", json_data=json_data)
        if isinstance(result, dict) and result.get("success") is False:
            return result

        return success_response(data=result.get("data", result))

    def get_sales_stat(
        self,
        start_date: str,
        end_date: str,
        department_id: Optional[str] = None,
        group_by: str = "month",
    ) -> dict:
        params = {
            "start_date": start_date,
            "end_date": end_date,
            "group_by": group_by,
        }
        if department_id:
            params["department_id"] = department_id

        result = self._request(method="GET", path="/sales/statistics", params=params)
        if isinstance(result, dict) and result.get("success") is False:
            return result

        return success_response(data=result.get("data", result))
