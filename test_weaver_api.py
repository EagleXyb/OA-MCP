#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试致远V5部门接口
"""

import sys
import json
from clients.weaver_client import WeaverClient
from utils.logger import logger

def test_get_department_by_id():
    """测试获取部门详情接口"""
    print("=== 测试致远V5部门接口 ===")
    print()
    
    # 初始化客户端
    weaver_client = WeaverClient()
    
    # 测试用例 - 使用实际存在的部门ID
    test_cases = [
        9072522218380871047,  # 技术部
        -7445342341331663784,  # 需求组
        999999999999999         # 不存在的部门ID
    ]
    
    for department_id in test_cases:
        print(f"测试部门ID: {department_id}")
        print("-" * 50)
        
        try:
            # 调用接口
            result = weaver_client.get_department_by_id(department_id)
            
            # 输出结果
            print(f"响应结果: {json.dumps(result, ensure_ascii=False, indent=2)}")
            
            # 分析结果
            if result.get("success"):
                print("✅ 测试成功")
                data = result.get("data")
                if data:
                    print(f"部门名称: {data.get('name')}")
                    print(f"部门代码: {data.get('code')}")
            else:
                print("❌ 测试失败")
                error = result.get("error")
                if error:
                    print(f"错误信息: {error.get('message')}")
                    print(f"建议: {error.get('suggestion')}")
        except Exception as e:
            print(f"❌ 测试异常: {str(e)}")
        
        print()

def test_token_acquisition():
    """测试Token获取"""
    print("=== 测试Token获取 ===")
    print("-" * 50)
    
    weaver_client = WeaverClient()
    
    try:
        # 强制获取Token
        token = weaver_client._get_token()
        if token:
            print(f"✅ Token获取成功: {token[:20]}...")
        else:
            print("❌ Token获取失败")
    except Exception as e:
        print(f"❌ Token获取异常: {str(e)}")
    
    print()

if __name__ == "__main__":
    # 测试Token获取
    test_token_acquisition()
    
    # 测试部门接口
    test_get_department_by_id()
    
    print("=== 测试完成 ===")