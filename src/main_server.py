"""
网络互联互通诊断MCP服务器主程序
整合所有功能模块并提供统一的MCP服务接口
"""

import asyncio
import json
import time
import socket
from typing import Dict, List, Optional, Any
from datetime import datetime

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent, ImageContent, EmbeddedResource

from .network_tools import NetworkTools
from .ip_location_db import IPLocationDatabase


class NetworkDiagnosticMCPServer:
    """网络互联互通诊断MCP服务器"""
    
    def __init__(self):
        self.server = Server("network-diagnostic")
        self.network_tools = NetworkTools()
        self.ip_db = IPLocationDatabase()
        self.diagnostic_results = {}
        
        # 注册工具
        self.setup_tools()
    
    def setup_tools(self):
        """设置MCP工具"""
        
        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            """列出所有可用的诊断工具"""
            return [
                Tool(
                    name="dns_lookup",
                    description="DNS解析查询，支持A、AAAA、MX、TXT、NS、CNAME等记录类型",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "hostname": {
                                "type": "string",
                                "description": "要解析的主机名"
                            },
                            "record_type": {
                                "type": "string",
                                "description": "DNS记录类型 (A, AAAA, MX, TXT, NS, CNAME)",
                                "default": "A"
                            }
                        },
                        "required": ["hostname"]
                    }
                ),
                Tool(
                    name="ping_test",
                    description="网络连通性测试，使用ICMP协议检测主机是否可达",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "host": {
                                "type": "string",
                                "description": "目标主机IP或域名"
                            },
                            "count": {
                                "type": "integer",
                                "description": "ping测试次数",
                                "default": 4
                            }
                        },
                        "required": ["host"]
                    }
                ),
                Tool(
                    name="tcping_test",
                    description="TCP端口连通性测试，检测特定端口的开放状态",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "host": {
                                "type": "string",
                                "description": "目标主机IP或域名"
                            },
                            "port": {
                                "type": "integer",
                                "description": "目标端口号",
                                "default": 80
                            },
                            "count": {
                                "type": "integer",
                                "description": "测试次数",
                                "default": 4
                            }
                        },
                        "required": ["host"]
                    }
                ),
                Tool(
                    name="traceroute",
                    description="路由追踪，显示数据包到达目标主机的路径",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "host": {
                                "type": "string",
                                "description": "目标主机IP或域名"
                            },
                            "max_hops": {
                                "type": "integer",
                                "description": "最大跳数",
                                "default": 30
                            }
                        },
                        "required": ["host"]
                    }
                ),
                Tool(
                    name="mtr_test",
                    description="MTR网络质量测试，结合ping和traceroute的网络诊断工具",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "host": {
                                "type": "string",
                                "description": "目标主机IP或域名"
                            },
                            "count": {
                                "type": "integer",
                                "description": "每跳测试次数",
                                "default": 10
                            }
                        },
                        "required": ["host"]
                    }
                ),
                Tool(
                    name="ip_location_query",
                    description="IP地址归属查询，获取IP的地理位置和网络服务商信息",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "ip": {
                                "type": "string",
                                "description": "要查询的IP地址"
                            }
                        },
                        "required": ["ip"]
                    }
                ),
                Tool(
                    name="comprehensive_diagnostic",
                    description="综合网络诊断，执行DNS、Ping、TCPing、Traceroute等多项测试",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "host": {
                                "type": "string",
                                "description": "目标主机IP或域名"
                            },
                            "port": {
                                "type": "integer",
                                "description": "TCP测试端口",
                                "default": 80
                            },
                            "dns_types": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "要测试的DNS记录类型",
                                "default": ["A", "AAAA"]
                            }
                        },
                        "required": ["host"]
                    }
                ),
                Tool(
                    name="batch_ip_location_query",
                    description="批量IP地址归属查询",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "ips": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "要查询的IP地址列表"
                            }
                        },
                        "required": ["ips"]
                    }
                ),
                Tool(
                    name="network_health_check",
                    description="网络健康检查，评估网络连接质量和稳定性",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "host": {
                                "type": "string",
                                "description": "目标主机IP或域名"
                            },
                            "duration": {
                                "type": "integer",
                                "description": "检查持续时间（秒）",
                                "default": 60
                            },
                            "interval": {
                                "type": "integer",
                                "description": "检查间隔（秒）",
                                "default": 5
                            }
                        },
                        "required": ["host"]
                    }
                )
            ]
        
        @self.server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """调用具体的诊断工具"""
            
            try:
                if name == "dns_lookup":
                    return await self.handle_dns_lookup(arguments)
                elif name == "ping_test":
                    return await self.handle_ping_test(arguments)
                elif name == "tcping_test":
                    return await self.handle_tcping_test(arguments)
                elif name == "traceroute":
                    return await self.handle_traceroute(arguments)
                elif name == "mtr_test":
                    return await self.handle_mtr_test(arguments)
                elif name == "ip_location_query":
                    return await self.handle_ip_location_query(arguments)
                elif name == "comprehensive_diagnostic":
                    return await self.handle_comprehensive_diagnostic(arguments)
                elif name == "batch_ip_location_query":
                    return await self.handle_batch_ip_location_query(arguments)
                elif name == "network_health_check":
                    return await self.handle_network_health_check(arguments)
                else:
                    return [TextContent(type="text", text=f"未知工具: {name}")]
                    
            except Exception as e:
                return [TextContent(type="text", text=f"工具调用失败: {str(e)}")]
    
    async def handle_dns_lookup(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """处理DNS查询"""
        hostname = arguments.get("hostname")
        record_type = arguments.get("record_type", "A")
        
        result = self.network_tools.dns_lookup(hostname, record_type)
        
        if result["status"] == "success":
            response_text = f"DNS解析结果 ({record_type}记录):\n"
            response_text += f"主机名: {hostname}\n"
            response_text += f"响应时间: {result['response_time']}ms\n"
            response_text += f"解析结果: {', '.join(result['records'])}"
        else:
            response_text = f"DNS解析失败: {result['error']}"
        
        return [TextContent(type="text", text=response_text)]
    
    async def handle_ping_test(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """处理Ping测试"""
        host = arguments.get("host")
        count = arguments.get("count", 4)
        
        result = self.network_tools.ping_test(host, count)
        
        if result["status"] == "success":
            response_text = f"Ping测试结果:\n"
            response_text += f"目标主机: {host}\n"
            response_text += f"发送包数: {result['packets_sent']}\n"
            response_text += f"接收包数: {result['packets_received']}\n"
            response_text += f"丢包率: {result['packet_loss']}%\n"
            response_text += f"最小延迟: {result['min_time']}ms\n"
            response_text += f"最大延迟: {result['max_time']}ms\n"
            response_text += f"平均延迟: {result['avg_time']}ms"
        else:
            response_text = f"Ping测试失败: {result['error']}"
        
        return [TextContent(type="text", text=response_text)]
    
    async def handle_tcping_test(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """处理TCP端口测试"""
        host = arguments.get("host")
        port = arguments.get("port", 80)
        count = arguments.get("count", 4)
        
        result = self.network_tools.tcping_test(host, port, count)
        
        if result["status"] == "success":
            response_text = f"TCP端口测试结果:\n"
            response_text += f"目标地址: {host}:{port}\n"
            response_text += f"成功次数: {result['success_count']}\n"
            response_text += f"失败次数: {result['failed_count']}\n"
            response_text += f"成功率: {result['success_rate']}%\n"
            response_text += f"最小延迟: {result['min_time']}ms\n"
            response_text += f"最大延迟: {result['max_time']}ms\n"
            response_text += f"平均延迟: {result['avg_time']}ms"
        else:
            response_text = f"TCP端口测试失败: {result['error']}"
        
        return [TextContent(type="text", text=response_text)]
    
    async def handle_traceroute(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """处理路由追踪"""
        host = arguments.get("host")
        max_hops = arguments.get("max_hops", 30)
        
        result = self.network_tools.traceroute(host, max_hops)
        
        if result["status"] == "success":
            response_text = f"路由追踪结果:\n"
            response_text += f"目标主机: {host}\n"
            response_text += f"总跳数: {result['total_hops']}\n"
            response_text += f"是否到达目标: {'是' if result['destination_reached'] else '否'}\n\n"
            
            if result['hops']:
                response_text += "路由路径:\n"
                for hop in result['hops']:
                    if hop['hosts']:
                        response_text += f"跳{hop['hop']}: {', '.join(hop['hosts'])}"
                        if hop['times']:
                            response_text += f" (延迟: {', '.join(map(str, hop['times']))}ms)"
                        response_text += "\n"
        else:
            response_text = f"路由追踪失败: {result['error']}"
        
        return [TextContent(type="text", text=response_text)]
    
    async def handle_mtr_test(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """处理MTR测试"""
        host = arguments.get("host")
        count = arguments.get("count", 10)
        
        result = self.network_tools.mtr_test(host, count)
        
        if result["status"] == "success":
            response_text = f"MTR网络质量测试结果:\n"
            response_text += f"目标主机: {host}\n"
            
            if result['summary']:
                summary = result['summary']
                response_text += f"总跳数: {summary['total_hops']}\n"
                response_text += f"平均丢包率: {summary['average_packet_loss']}%\n"
                response_text += f"平均延迟: {summary['average_response_time']}ms\n"
                response_text += f"最小延迟: {summary['min_response_time']}ms\n"
                response_text += f"最大延迟: {summary['max_response_time']}ms\n\n"
            
            if result['hops']:
                response_text += "各跳详情:\n"
                for hop in result['hops']:
                    response_text += f"跳{hop['hop']} ({hop['host']}): "
                    response_text += f"丢包率{hop['packet_loss']}%, 平均延迟{hop['avg_time']}ms\n"
        else:
            response_text = f"MTR测试失败: {result['error']}"
        
        return [TextContent(type="text", text=response_text)]
    
    async def handle_ip_location_query(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """处理IP归属查询"""
        ip = arguments.get("ip")
        
        result = self.ip_db.query_ip(ip)
        
        if result:
            response_text = f"IP地址归属查询结果:\n"
            response_text += f"IP地址: {ip}\n"
            response_text += f"国家: {result['country']}\n"
            response_text += f"地区: {result['region']}\n"
            response_text += f"城市: {result['city']}\n"
            response_text += f"ISP: {result['isp']}\n"
            response_text += f"位置: {result['location']}\n"
            if result['latitude'] != 0 or result['longitude'] != 0:
                response_text += f"坐标: {result['latitude']}, {result['longitude']}"
        else:
            response_text = f"未找到IP {ip} 的归属信息"
        
        return [TextContent(type="text", text=response_text)]
    
    async def handle_comprehensive_diagnostic(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """处理综合网络诊断"""
        host = arguments.get("host")
        port = arguments.get("port", 80)
        dns_types = arguments.get("dns_types", ["A", "AAAA"])
        
        response_text = f"综合网络诊断报告\n"
        response_text += f"目标主机: {host}\n"
        response_text += f"诊断时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        response_text += "=" * 50 + "\n\n"
        
        # DNS解析
        response_text += "【DNS解析】\n"
        for dns_type in dns_types:
            dns_result = self.network_tools.dns_lookup(host, dns_type)
            if dns_result["status"] == "success":
                response_text += f"{dns_type}记录: {', '.join(dns_result['records'])}\n"
            else:
                response_text += f"{dns_type}记录: 解析失败\n"
        response_text += "\n"
        
        # Ping测试
        response_text += "【网络连通性】\n"
        ping_result = self.network_tools.ping_test(host)
        if ping_result["status"] == "success":
            response_text += f"丢包率: {ping_result['packet_loss']}%\n"
            response_text += f"平均延迟: {ping_result['avg_time']}ms\n"
        else:
            response_text += "Ping测试失败\n"
        response_text += "\n"
        
        # TCP端口测试
        response_text += "【端口连通性】\n"
        tcping_result = self.network_tools.tcping_test(host, port)
        if tcping_result["status"] == "success":
            response_text += f"端口{port}成功率: {tcping_result['success_rate']}%\n"
            response_text += f"平均延迟: {tcping_result['avg_time']}ms\n"
        else:
            response_text += f"端口{port}测试失败\n"
        response_text += "\n"
        
        # 路由追踪
        response_text += "【路由路径】\n"
        traceroute_result = self.network_tools.traceroute(host, max_hops=15)
        if traceroute_result["status"] == "success":
            response_text += f"总跳数: {traceroute_result['total_hops']}\n"
            if traceroute_result['hops']:
                response_text += "关键节点:\n"
                for hop in traceroute_result['hops'][:5]:  # 只显示前5跳
                    if hop['hosts']:
                        response_text += f"  跳{hop['hop']}: {hop['hosts'][0]}\n"
        else:
            response_text += "路由追踪失败\n"
        
        return [TextContent(type="text", text=response_text)]
    
    async def handle_batch_ip_location_query(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """处理批量IP归属查询"""
        ips = arguments.get("ips", [])
        
        if not ips:
            return [TextContent(type="text", text="请提供要查询的IP地址列表")]
        
        results = self.ip_db.batch_query(ips)
        
        response_text = "批量IP归属查询结果:\n\n"
        for ip, result in results.items():
            if result:
                response_text += f"{ip}: {result['location']} ({result['isp']})\n"
            else:
                response_text += f"{ip}: 未找到归属信息\n"
        
        return [TextContent(type="text", text=response_text)]
    
    async def handle_network_health_check(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """处理网络健康检查"""
        host = arguments.get("host")
        duration = arguments.get("duration", 60)
        interval = arguments.get("interval", 5)
        
        response_text = f"网络健康检查报告\n"
        response_text += f"目标主机: {host}\n"
        response_text += f"检查时长: {duration}秒\n"
        response_text += f"检查间隔: {interval}秒\n"
        response_text += f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        response_text += "=" * 50 + "\n\n"
        
        ping_results = []
        tcping_results = []
        
        # 执行周期性检查
        for i in range(0, duration, interval):
            # Ping测试
            ping_result = self.network_tools.ping_test(host, count=1)
            if ping_result["status"] == "success":
                ping_results.append({
                    'time': i,
                    'loss': ping_result['packet_loss'],
                    'delay': ping_result['avg_time']
                })
            
            # TCP端口测试
            tcping_result = self.network_tools.tcping_test(host, 80, count=1)
            if tcping_result["status"] == "success":
                tcping_results.append({
                    'time': i,
                    'success': tcping_result['success_rate'],
                    'delay': tcping_result['avg_time']
                })
            
            await asyncio.sleep(interval)
        
        # 分析结果
        if ping_results:
            avg_loss = sum(r['loss'] for r in ping_results) / len(ping_results)
            avg_delay = sum(r['delay'] for r in ping_results) / len(ping_results)
            max_delay = max(r['delay'] for r in ping_results)
            min_delay = min(r['delay'] for r in ping_results)
            
            response_text += "【网络连通性分析】\n"
            response_text += f"平均丢包率: {avg_loss:.1f}%\n"
            response_text += f"平均延迟: {avg_delay:.1f}ms\n"
            response_text += f"最大延迟: {max_delay}ms\n"
            response_text += f"最小延迟: {min_delay}ms\n"
            response_text += f"延迟抖动: {max_delay - min_delay}ms\n\n"
        
        if tcping_results:
            avg_success = sum(r['success'] for r in tcping_results) / len(tcping_results)
            avg_tcp_delay = sum(r['delay'] for r in tcping_results) / len(tcping_results)
            
            response_text += "【端口连通性分析】\n"
            response_text += f"平均成功率: {avg_success:.1f}%\n"
            response_text += f"平均TCP延迟: {avg_tcp_delay:.1f}ms\n\n"
        
        # 网络质量评估
        response_text += "【网络质量评估】\n"
        if ping_results and ping_results[0]['loss'] < 1:
            if avg_delay < 50:
                response_text += "网络质量: 优秀\n"
            elif avg_delay < 100:
                response_text += "网络质量: 良好\n"
            elif avg_delay < 200:
                response_text += "网络质量: 一般\n"
            else:
                response_text += "网络质量: 较差\n"
        else:
            response_text += "网络质量: 严重问题（高丢包率）\n"
        
        response_text += f"\n检查完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        return [TextContent(type="text", text=response_text)]
    
    async def run(self):
        """运行MCP服务器"""
        print("网络互联互通诊断MCP服务器启动...")
        print(f"IP归属数据库状态: {'已加载' if self.ip_db.is_loaded else '未加载'}")
        
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )


async def main():
    """主函数"""
    server = NetworkDiagnosticMCPServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())