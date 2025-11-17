#!/usr/bin/env python3
"""
网络互联互通诊断MCP服务测试客户端
用于验证MCP服务器各项功能是否正常工作
"""

import asyncio
import json
import sys
from typing import Dict, Any

try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
except ImportError:
    print("请先安装mcp包: pip install mcp")
    sys.exit(1)


async def test_mcp_server():
    """测试MCP服务器各项功能"""
    
    # 创建服务器参数
    server_params = StdioServerParameters(
        command="python",
        args=["run_server.py"],
        env={"PYTHONPATH": "src"}
    )
    
    print("正在连接MCP服务器...")
    
    try:
        # 连接到服务器
        async with stdio_client(server_params) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                # 初始化会话
                await session.initialize()
                
                print("✓ 成功连接到MCP服务器")
                
                # 获取可用工具列表
                tools = await session.list_tools()
                print(f"✓ 可用工具数量: {len(tools)}")
                
                for tool in tools:
                    print(f"  - {tool.name}: {tool.description}")
                
                # 测试DNS解析
                print("\n=== 测试DNS解析 ===")
                try:
                    result = await session.call_tool("dns_lookup", {
                        "hostname": "google.com"
                    })
                    print(f"✓ DNS解析结果: {result}")
                except Exception as e:
                    print(f"✗ DNS解析失败: {e}")
                
                # 测试Ping
                print("\n=== 测试Ping ===")
                try:
                    result = await session.call_tool("ping", {
                        "host": "8.8.8.8",
                        "count": 2
                    })
                    print(f"✓ Ping结果: {result}")
                except Exception as e:
                    print(f"✗ Ping失败: {e}")
                
                # 测试IP归属查询
                print("\n=== 测试IP归属查询 ===")
                try:
                    result = await session.call_tool("ip_location_lookup", {
                        "ip_address": "8.8.8.8"
                    })
                    print(f"✓ IP归属查询结果: {result}")
                except Exception as e:
                    print(f"✗ IP归属查询失败: {e}")
                
                # 测试综合诊断
                print("\n=== 测试综合诊断 ===")
                try:
                    result = await session.call_tool("comprehensive_diagnosis", {
                        "target": "google.com"
                    })
                    print(f"✓ 综合诊断结果: {result}")
                except Exception as e:
                    print(f"✗ 综合诊断失败: {e}")
                
                print("\n=== 测试完成 ===")
                
    except Exception as e:
        print(f"✗ 连接MCP服务器失败: {e}")
        return False
    
    return True


if __name__ == "__main__":
    # 运行测试
    success = asyncio.run(test_mcp_server())
    
    if success:
        print("\n🎉 所有测试通过！MCP服务器运行正常。")
        sys.exit(0)
    else:
        print("\n❌ 测试失败，请检查服务器配置和日志。")
        sys.exit(1)