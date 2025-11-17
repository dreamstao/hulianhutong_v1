"""
网络工具模块
提供DNS解析、ping测试、tcping测试、traceroute和MTR等网络诊断功能
"""

import socket
import subprocess
import time
import re
from typing import Dict, List, Optional, Tuple
import dns.resolver
import dns.exception
from concurrent.futures import ThreadPoolExecutor, as_completed


class NetworkTools:
    """网络诊断工具类"""
    
    def __init__(self):
        self.timeout = 5
        self.max_hops = 30
        
    def dns_lookup(self, hostname: str, record_type: str = 'A') -> Dict:
        """
        DNS解析功能
        
        Args:
            hostname: 主机名
            record_type: DNS记录类型 (A, AAAA, MX, TXT, NS, CNAME)
            
        Returns:
            包含解析结果的字典
        """
        result = {
            'hostname': hostname,
            'record_type': record_type,
            'records': [],
            'response_time': 0,
            'status': 'success',
            'error': None
        }
        
        try:
            start_time = time.time()
            
            if record_type == 'A':
                answers = dns.resolver.resolve(hostname, 'A')
                result['records'] = [str(rdata) for rdata in answers]
            elif record_type == 'AAAA':
                answers = dns.resolver.resolve(hostname, 'AAAA')
                result['records'] = [str(rdata) for rdata in answers]
            elif record_type == 'MX':
                answers = dns.resolver.resolve(hostname, 'MX')
                result['records'] = [f"{rdata.exchange} {rdata.preference}" for rdata in answers]
            elif record_type == 'TXT':
                answers = dns.resolver.resolve(hostname, 'TXT')
                result['records'] = [str(rdata) for rdata in answers]
            elif record_type == 'NS':
                answers = dns.resolver.resolve(hostname, 'NS')
                result['records'] = [str(rdata) for rdata in answers]
            elif record_type == 'CNAME':
                answers = dns.resolver.resolve(hostname, 'CNAME')
                result['records'] = [str(rdata) for rdata in answers]
            else:
                result['status'] = 'error'
                result['error'] = f"不支持的记录类型: {record_type}"
                
            result['response_time'] = round((time.time() - start_time) * 1000, 2)
            
        except dns.exception.DNSException as e:
            result['status'] = 'error'
            result['error'] = str(e)
        except Exception as e:
            result['status'] = 'error'
            result['error'] = f"DNS解析失败: {str(e)}"
            
        return result
    
    def ping_test(self, host: str, count: int = 4) -> Dict:
        """
        Ping测试功能
        
        Args:
            host: 目标主机
            count: ping次数
            
        Returns:
            包含ping结果的字典
        """
        result = {
            'host': host,
            'count': count,
            'packets_sent': 0,
            'packets_received': 0,
            'packet_loss': 0.0,
            'min_time': 0,
            'max_time': 0,
            'avg_time': 0,
            'status': 'success',
            'error': None
        }
        
        try:
            # Windows系统使用不同的ping命令格式
            if subprocess.os.name == 'nt':
                cmd = ['ping', '-n', str(count), host]
            else:
                cmd = ['ping', '-c', str(count), host]
                
            process = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if process.returncode == 0:
                output = process.stdout
                
                # 解析ping输出
                if subprocess.os.name == 'nt':  # Windows
                    # 解析数据包统计
                    packet_match = re.search(r'发送 = (\d+).*接收 = (\d+).*丢失 = (\d+)', output)
                    if packet_match:
                        result['packets_sent'] = int(packet_match.group(1))
                        result['packets_received'] = int(packet_match.group(2))
                        result['packet_loss'] = float(packet_match.group(3))
                    
                    # 解析时间统计
                    time_match = re.search(r'最短 = (\d+)ms.*最长 = (\d+)ms.*平均 = (\d+)ms', output)
                    if time_match:
                        result['min_time'] = int(time_match.group(1))
                        result['max_time'] = int(time_match.group(2))
                        result['avg_time'] = int(time_match.group(3))
                        
                else:  # Linux/Mac
                    # 解析数据包统计
                    packet_match = re.search(r'(\d+) packets transmitted.*?(\d+) received', output)
                    if packet_match:
                        result['packets_sent'] = int(packet_match.group(1))
                        result['packets_received'] = int(packet_match.group(2))
                        result['packet_loss'] = round((1 - result['packets_received'] / result['packets_sent']) * 100, 1)
                    
                    # 解析时间统计
                    time_match = re.search(r'min/avg/max.*?= (\d+\.?\d*)/(\d+\.?\d*)/(\d+\.?\d*)', output)
                    if time_match:
                        result['min_time'] = float(time_match.group(1))
                        result['avg_time'] = float(time_match.group(2))
                        result['max_time'] = float(time_match.group(3))
            else:
                result['status'] = 'error'
                result['error'] = f"Ping命令执行失败: {process.stderr}"
                
        except subprocess.TimeoutExpired:
            result['status'] = 'error'
            result['error'] = "Ping超时"
        except Exception as e:
            result['status'] = 'error'
            result['error'] = f"Ping测试失败: {str(e)}"
            
        return result
    
    def tcping_test(self, host: str, port: int = 80, count: int = 4) -> Dict:
        """
        TCP端口连通性测试
        
        Args:
            host: 目标主机
            port: 目标端口
            count: 测试次数
            
        Returns:
            包含tcping结果的字典
        """
        result = {
            'host': host,
            'port': port,
            'count': count,
            'success_count': 0,
            'failed_count': 0,
            'success_rate': 0.0,
            'min_time': 0,
            'max_time': 0,
            'avg_time': 0,
            'status': 'success',
            'error': None
        }
        
        response_times = []
        
        for i in range(count):
            try:
                start_time = time.time()
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(self.timeout)
                
                connection_result = sock.connect_ex((host, port))
                response_time = (time.time() - start_time) * 1000
                
                sock.close()
                
                if connection_result == 0:
                    result['success_count'] += 1
                    response_times.append(response_time)
                else:
                    result['failed_count'] += 1
                    
            except Exception as e:
                result['failed_count'] += 1
                
        # 计算统计信息
        if response_times:
            result['min_time'] = round(min(response_times), 2)
            result['max_time'] = round(max(response_times), 2)
            result['avg_time'] = round(sum(response_times) / len(response_times), 2)
            
        result['success_rate'] = round((result['success_count'] / count) * 100, 1)
        
        return result
    
    def traceroute(self, host: str, max_hops: int = 30) -> Dict:
        """
        路由追踪功能
        
        Args:
            host: 目标主机
            max_hops: 最大跳数
            
        Returns:
            包含traceroute结果的字典
        """
        result = {
            'host': host,
            'max_hops': max_hops,
            'hops': [],
            'destination_reached': False,
            'total_hops': 0,
            'status': 'success',
            'error': None
        }
        
        try:
            # Windows系统使用tracert，其他系统使用traceroute
            if subprocess.os.name == 'nt':
                cmd = ['tracert', '-d', '-h', str(max_hops), host]
            else:
                cmd = ['traceroute', '-n', '-m', str(max_hops), host]
                
            process = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            
            if process.returncode == 0:
                output = process.stdout
                
                # 解析traceroute输出
                lines = output.split('\n')
                
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue
                        
                    # 解析跳数信息
                    hop_match = None
                    if subprocess.os.name == 'nt':  # Windows格式
                        hop_match = re.match(r'^\s*(\d+)\s+(.+)$', line)
                    else:  # Linux/Mac格式
                        hop_match = re.match(r'^\s*(\d+)\s+(.+)$', line)
                    
                    if hop_match:
                        hop_num = int(hop_match.group(1))
                        hop_info = hop_match.group(2)
                        
                        # 解析每个跳的详细信息
                        hop_data = {
                            'hop': hop_num,
                            'hosts': [],
                            'times': []
                        }
                        
                        # 提取IP地址和响应时间
                        ip_matches = re.findall(r'(\d+\.\d+\.\d+\.\d+)', hop_info)
                        time_matches = re.findall(r'(\d+\.?\d*)\s*ms', hop_info)
                        
                        hop_data['hosts'] = ip_matches
                        hop_data['times'] = [float(t) for t in time_matches]
                        
                        result['hops'].append(hop_data)
                        
                        # 检查是否到达目标
                        if ip_matches and len(result['hops']) > 0:
                            result['destination_reached'] = True
                            
                result['total_hops'] = len(result['hops'])
            else:
                result['status'] = 'error'
                result['error'] = f"Traceroute执行失败: {process.stderr}"
                
        except subprocess.TimeoutExpired:
            result['status'] = 'error'
            result['error'] = "Traceroute超时"
        except Exception as e:
            result['status'] = 'error'
            result['error'] = f"Traceroute失败: {str(e)}"
            
        return result
    
    def mtr_test(self, host: str, count: int = 10) -> Dict:
        """
        MTR网络质量测试（结合ping和traceroute）
        
        Args:
            host: 目标主机
            count: 每跳测试次数
            
        Returns:
            包含MTR结果的字典
        """
        result = {
            'host': host,
            'count': count,
            'hops': [],
            'summary': {},
            'status': 'success',
            'error': None
        }
        
        try:
            # 首先执行traceroute获取路由路径
            traceroute_result = self.traceroute(host)
            
            if traceroute_result['status'] != 'success':
                result['status'] = 'error'
                result['error'] = traceroute_result['error']
                return result
            
            # 对每个跳执行ping测试
            with ThreadPoolExecutor(max_workers=5) as executor:
                future_to_hop = {}
                
                for hop in traceroute_result['hops']:
                    if hop['hosts']:
                        # 对每个主机地址执行ping测试
                        for host_ip in hop['hosts'][:1]:  # 只测试第一个IP
                            future = executor.submit(self.ping_test, host_ip, min(count, 3))
                            future_to_hop[future] = {
                                'hop_num': hop['hop'],
                                'host_ip': host_ip,
                                'original_hop': hop
                            }
                
                # 收集结果
                for future in as_completed(future_to_hop):
                    hop_info = future_to_hop[future]
                    ping_result = future.result()
                    
                    hop_data = {
                        'hop': hop_info['hop_num'],
                        'host': hop_info['host_ip'],
                        'ping_result': ping_result,
                        'packet_loss': ping_result['packet_loss'],
                        'avg_time': ping_result['avg_time']
                    }
                    
                    result['hops'].append(hop_data)
            
            # 计算汇总信息
            if result['hops']:
                total_loss = sum(hop['packet_loss'] for hop in result['hops'])
                avg_times = [hop['avg_time'] for hop in result['hops'] if hop['avg_time'] > 0]
                
                result['summary'] = {
                    'total_hops': len(result['hops']),
                    'average_packet_loss': round(total_loss / len(result['hops']), 1),
                    'average_response_time': round(sum(avg_times) / len(avg_times), 1) if avg_times else 0,
                    'max_response_time': max(avg_times) if avg_times else 0,
                    'min_response_time': min(avg_times) if avg_times else 0
                }
            
        except Exception as e:
            result['status'] = 'error'
            result['error'] = f"MTR测试失败: {str(e)}"
            
        return result


# 测试代码
if __name__ == "__main__":
    tools = NetworkTools()
    
    # 测试DNS解析
    print("=== DNS解析测试 ===")
    dns_result = tools.dns_lookup("baidu.com")
    print(f"DNS解析结果: {dns_result}")
    
    # 测试Ping
    print("\n=== Ping测试 ===")
    ping_result = tools.ping_test("8.8.8.8", count=2)
    print(f"Ping测试结果: {ping_result}")
    
    # 测试TCPing
    print("\n=== TCPing测试 ===")
    tcping_result = tools.tcping_test("baidu.com", 80, count=2)
    print(f"TCPing测试结果: {tcping_result}")
    
    # 测试Traceroute
    print("\n=== Traceroute测试 ===")
    traceroute_result = tools.traceroute("8.8.8.8", max_hops=5)
    print(f"Traceroute测试结果: {traceroute_result}")
    
    # 测试MTR
    print("\n=== MTR测试 ===")
    mtr_result = tools.mtr_test("8.8.8.8", count=2)
    print(f"MTR测试结果: {mtr_result}")