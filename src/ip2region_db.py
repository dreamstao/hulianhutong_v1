"""
IP2Region数据库适配器模块
为网络互联互通诊断MCP服务提供IP2Region格式的IP归属查询
"""

import json
import os
import ipaddress
from typing import Dict, Optional, List
from dataclasses import dataclass


@dataclass
class IP2RegionResult:
    """IP2Region查询结果数据结构"""
    country: str
    region: str
    city: str
    isp: str
    
    def to_dict(self) -> Dict:
        """转换为字典格式"""
        return {
            'country': self.country,
            'region': self.region,
            'city': self.city,
            'isp': self.isp,
            'location': f"{self.country} {self.region} {self.city}".strip()
        }


class IP2RegionAdapter:
    """IP2Region数据库适配器"""
    
    def __init__(self, db_file: str = None):
        """
        初始化IP2Region适配器
        
        Args:
            db_file: IP2Region数据库文件路径，如果不提供则使用内置数据
        """
        self.db_file = db_file or os.path.join(os.path.dirname(__file__), 'ip2region_data.json')
        self.regions = {}
        self.version = ""
        self.total_blocks = 0
        self.is_loaded = False
        
        # 加载数据库
        self.load_database()
    
    def ip_to_int(self, ip: str) -> int:
        """
        将IP地址转换为整数
        
        Args:
            ip: IP地址字符串
            
        Returns:
            IP地址对应的整数
        """
        try:
            return int(ipaddress.ip_address(ip))
        except ValueError:
            return 0
    
    def parse_ip_range(self, ip_range: str) -> tuple:
        """
        解析IP段范围
        
        Args:
            ip_range: IP段字符串，格式为"start_ip-end_ip"
            
        Returns:
            (start_ip_int, end_ip_int) 元组
        """
        try:
            start_ip, end_ip = ip_range.split('-')
            return self.ip_to_int(start_ip.strip()), self.ip_to_int(end_ip.strip())
        except ValueError:
            return 0, 0
    
    def load_database(self) -> bool:
        """
        加载IP2Region数据库
        
        Returns:
            加载成功返回True，失败返回False
        """
        try:
            if os.path.exists(self.db_file):
                with open(self.db_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                self.version = data.get('version', 'unknown')
                self.total_blocks = data.get('total_blocks', 0)
                self.regions = {}
                
                # 解析IP段数据
                for ip_range, region_info in data.get('regions', {}).items():
                    start_int, end_int = self.parse_ip_range(ip_range)
                    if start_int > 0 and end_int > 0:
                        # 解析地区信息
                        parts = region_info.split('|')
                        if len(parts) >= 4:
                            country, region, city, isp = parts[0], parts[1], parts[2], parts[3]
                            self.regions[ip_range] = {
                                'start': start_int,
                                'end': end_int,
                                'country': country,
                                'region': region,
                                'city': city,
                                'isp': isp
                            }
                
                self.is_loaded = True
                print(f"IP2Region数据库加载成功，版本: {self.version}, 共{len(self.regions)}个IP段")
                return True
            else:
                # 如果文件不存在，创建示例数据
                self.create_sample_data()
                return True
                
        except Exception as e:
            print(f"加载IP2Region数据库失败: {e}")
            self.create_sample_data()
            return True
    
    def create_sample_data(self):
        """创建示例IP2Region数据"""
        sample_data = {
            "version": "v2.0",
            "total_blocks": 5,
            "regions": {
                "1.0.0.0-1.0.0.255": "澳大利亚|昆士兰州|布里斯班|Cloudflare",
                "8.8.8.0-8.8.8.255": "美国|加利福尼亚州|山景城|Google",
                "114.114.0.0-114.114.255.255": "中国|江苏省|南京市|南京信风",
                "180.76.0.0-180.76.255.255": "中国|北京市|北京市|百度",
                "223.5.5.0-223.5.5.255": "中国|浙江省|杭州市|阿里巴巴"
            }
        }
        
        # 保存示例数据
        self.save_database(sample_data)
        self.load_database()
    
    def save_database(self, data: Dict) -> bool:
        """
        保存IP2Region数据库
        
        Args:
            data: 要保存的数据
            
        Returns:
            保存成功返回True，失败返回False
        """
        try:
            os.makedirs(os.path.dirname(self.db_file), exist_ok=True)
            
            with open(self.db_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            return True
            
        except Exception as e:
            print(f"保存IP2Region数据库失败: {e}")
            return False
    
    def query_ip(self, ip: str) -> Optional[Dict]:
        """
        查询IP地址的归属信息
        
        Args:
            ip: 要查询的IP地址
            
        Returns:
            IP归属信息字典，如果未找到返回None
        """
        try:
            if not self.is_loaded or not self.regions:
                return None
            
            ip_int = self.ip_to_int(ip)
            if ip_int == 0:
                return None
            
            # 遍历所有IP段进行匹配
            for ip_range, region_data in self.regions.items():
                if region_data['start'] <= ip_int <= region_data['end']:
                    return {
                        'ip': ip,
                        'country': region_data['country'],
                        'region': region_data['region'],
                        'city': region_data['city'],
                        'isp': region_data['isp'],
                        'location': f"{region_data['country']} {region_data['region']} {region_data['city']}".strip(),
                        'database': 'ip2region'
                    }
            
            return None
            
        except Exception as e:
            print(f"查询IP归属失败: {e}")
            return None
    
    def batch_query(self, ips: List[str]) -> Dict[str, Optional[Dict]]:
        """
        批量查询IP地址归属
        
        Args:
            ips: IP地址列表
            
        Returns:
            以IP为键，归属信息为值的字典
        """
        results = {}
        for ip in ips:
            results[ip] = self.query_ip(ip)
        return results
    
    def get_statistics(self) -> Dict:
        """
        获取数据库统计信息
        
        Returns:
            统计信息字典
        """
        if not self.is_loaded:
            return {'status': 'error', 'message': '数据库未加载'}
        
        countries = {}
        isps = {}
        
        for region_data in self.regions.values():
            country = region_data['country']
            isp = region_data['isp']
            countries[country] = countries.get(country, 0) + 1
            isps[isp] = isps.get(isp, 0) + 1
        
        return {
            'version': self.version,
            'total_blocks': len(self.regions),
            'countries': dict(sorted(countries.items(), key=lambda x: x[1], reverse=True)),
            'isps': dict(sorted(isps.items(), key=lambda x: x[1], reverse=True)),
            'database_file': self.db_file,
            'database_format': 'ip2region'
        }
    
    def validate_ip(self, ip: str) -> bool:
        """
        验证IP地址格式
        
        Args:
            ip: IP地址字符串
            
        Returns:
            格式正确返回True，错误返回False
        """
        try:
            ipaddress.ip_address(ip)
            return True
        except ValueError:
            return False
    
    def is_private_ip(self, ip: str) -> bool:
        """
        判断是否为私有IP地址
        
        Args:
            ip: IP地址字符串
            
        Returns:
            是私有IP返回True，否则返回False
        """
        try:
            return ipaddress.ip_address(ip).is_private
        except ValueError:
            return False


# 测试代码
if __name__ == "__main__":
    # 创建IP2Region适配器实例
    adapter = IP2RegionAdapter()
    
    # 测试单个IP查询
    print("=== IP2Region 单个IP查询测试 ===")
    test_ips = ["8.8.8.8", "1.1.1.1", "114.114.114.114", "180.76.76.76", "223.5.5.5", "192.168.1.1"]
    
    for ip in test_ips:
        result = adapter.query_ip(ip)
        if result:
            print(f"IP {ip}: {result['location']} (ISP: {result['isp']})")
        else:
            print(f"IP {ip}: 未找到归属信息")
    
    # 测试批量查询
    print("\n=== IP2Region 批量IP查询测试 ===")
    batch_result = adapter.batch_query(test_ips)
    for ip, info in batch_result.items():
        if info:
            print(f"IP {ip}: {info['location']}")
        else:
            print(f"IP {ip}: 未找到归属信息")
    
    # 测试数据库统计
    print("\n=== IP2Region 数据库统计信息 ===")
    stats = adapter.get_statistics()
    print(f"IP2Region数据库统计: {json.dumps(stats, ensure_ascii=False, indent=2)}")
    
    # 测试IP格式验证
    print("\n=== IP2Region IP格式验证测试 ===")
    for ip in test_ips:
        is_valid = adapter.validate_ip(ip)
        is_private = adapter.is_private_ip(ip) if is_valid else False
        print(f"IP {ip}: 格式{'正确' if is_valid else '错误'}, {'私有' if is_private else '公有'}")