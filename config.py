import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    OA_BASE_URL = os.getenv("OA_BASE_URL", "https://oa.example.com/api")
    OA_API_KEY = os.getenv("OA_API_KEY", "")
    OA_TIMEOUT = int(os.getenv("OA_TIMEOUT", "30"))

    CRM_BASE_URL = os.getenv("CRM_BASE_URL", "https://crm.example.com/api")
    CRM_API_KEY = os.getenv("CRM_API_KEY", "")
    CRM_TIMEOUT = int(os.getenv("CRM_TIMEOUT", "30"))

    MCP_SERVER_NAME = os.getenv("MCP_SERVER_NAME", "EnterpriseIntegrationMCP")
    MCP_SERVER_VERSION = os.getenv("MCP_SERVER_VERSION", "1.0.0")
    MCP_TRANSPORT = os.getenv("MCP_TRANSPORT", "stdio")
    MCP_HOST = os.getenv("MCP_HOST", "0.0.0.0")
    MCP_PORT = int(os.getenv("MCP_PORT", "8000"))

    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    SENSITIVE_FIELDS = os.getenv(
        "SENSITIVE_FIELDS", "phone,mobile,email,id_card,bank_card"
    ).split(",")

    DEFAULT_PAGE_SIZE = int(os.getenv("DEFAULT_PAGE_SIZE", "10"))
    MAX_PAGE_SIZE = int(os.getenv("MAX_PAGE_SIZE", "100"))


settings = Settings()
