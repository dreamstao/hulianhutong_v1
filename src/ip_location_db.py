"""
IP地址归属查询知识库模块
提供IP地址段管理和归属信息查询功能
"""

import json
import os
import ipaddress
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from bisect import bisect_right


@dataclass
class IPLocation:
    """IP归属信息数据结构"""
    start_ip: str
    end_ip: str
    country: str
    region: str
    city: str
    isp: str
    latitude: float = 0.0
    longitude: float = 0.0
    
    def to_dict(self) -> Dict:
        """转换为字典格式"""
        return {
            'start_ip': self.start_ip,
            'end_ip': self.end_ip,
            'country': self.country,
            'region': self.region,
            'city': self.city,
            'isp': self.isp,
            'latitude': self.latitude,
            'longitude': self.longitude
        }


class IPLocationDatabase:
    """IP地址归属数据库管理类"""
    
    def __init__(self, db_file: str = None):
        """
        初始化IP归属数据库
        
        Args:
            db_file: 数据库文件路径，如果不提供则使用内置数据
        """
        self.db_file = db_file or os.path.join(os.path.dirname(__file__), 'ip_location_data.json')
        self.locations: List[IPLocation] = []
        self.start_ips: List[int] = []  # 用于二分查找的IP整数列表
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
    
    def load_database(self) -> bool:
        """
        加载IP归属数据库
        
        Returns:
            加载成功返回True，失败返回False
        """
        try:
            if os.path.exists(self.db_file):
                with open(self.db_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                self.locations = []
                self.start_ips = []
                
                for item in data.get('locations', []):
                    location = IPLocation(
                        start_ip=item['start_ip'],
                        end_ip=item['end_ip'],
                        country=item['country'],
                        region=item['region'],
                        city=item['city'],
                        isp=item['isp'],
                        latitude=item.get('latitude', 0.0),
                        longitude=item.get('longitude', 0.0)
                    )
                    self.locations.append(location)
                    self.start_ips.append(self.ip_to_int(location.start_ip))
                
                # 按起始IP排序
                sorted_pairs = sorted(zip(self.start_ips, self.locations))
                self.start_ips = [pair[0] for pair in sorted_pairs]
                self.locations = [pair[1] for pair in sorted_pairs]
                
                self.is_loaded = True
                print(f"IP归属数据库加载成功，共{len(self.locations)}条记录")
                return True
            else:
                # 如果文件不存在，创建示例数据
                self.create_sample_data()
                return True
                
        except Exception as e:
            print(f"加载IP归属数据库失败: {e}")
            self.create_sample_data()
            return True
    
    def create_sample_data(self):
        """创建示例IP归属数据"""
        sample_data = [
            {
                "start_ip": "1.0.0.0",
                "end_ip": "1.0.0.255",
                "country": "澳大利亚",
                "region": "昆士兰州",
                "city": "布里斯班",
                "isp": "Cloudflare",
                "latitude": -27.4679,
                "longitude": 153.0328
            },
            {
                "start_ip": "8.8.8.0",
                "end_ip": "8.8.8.255",
                "country": "美国",
                "region": "加利福尼亚州",
                "city": "山景城",
                "isp": "Google",
                "latitude": 37.3861,
                "longitude": -122.0839
            },
            {
                "start_ip": "114.114.0.0",
                "end_ip": "114.114.255.255",
                "country": "中国",
                "region": "江苏省",
                "city": "南京市",
                "isp": "南京信风",
                "latitude": 32.0603,
                "longitude": 118.7969
            },
            {
                "start_ip": "180.76.0.0",
                "end_ip": "180.76.255.255",
                "country": "中国",
                "region": "北京市",
                "city": "北京市",
                "isp": "百度",
                "latitude": 39.9042,
                "longitude": 116.4074
            },
            {
                "start_ip": "223.5.5.0",
                "end_ip": "223.5.5.255",
                "country": "中国",
                "region": "浙江省",
                "city": "杭州市",
                "isp": "阿里巴巴",
                "latitude": 30.2741,
                "longitude": 120.1551
            }
        ]
        
        # 保存示例数据
        self.save_database({'locations': sample_data})
        self.load_database()
    
    def save_database(self, data: Dict = None) -> bool:
        """
        保存IP归属数据库
        
        Args:
            data: 要保存的数据，如果不提供则使用当前数据
            
        Returns:
            保存成功返回True，失败返回False
        """
        try:
            if data is None:
                data = {
                    'locations': [loc.to_dict() for loc in self.locations]
                }
            
            # 确保目录存在
            os.makedirs(os.path.dirname(self.db_file), exist_ok=True)
            
            with open(self.db_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            return True
            
        except Exception as e:
            print(f"保存IP归属数据库失败: {e}")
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
            ip_int = self.ip_to_int(ip)
            
            if not self.is_loaded or not self.start_ips:
                return None
            
            # 使用二分查找定位可能的IP段
            pos = bisect_right(self.start_ips, ip_int)
            
            if pos > 0:
                # 检查前一个位置开始的IP段
                for i in range(max(0, pos - 5), min(pos + 5, len(self.locations))):
                    location = self.locations[i]
                    start_int = self.ip_to_int(location.start_ip)
                    end_int = self.ip_to_int(location.end_ip)
                    
                    if start_int <= ip_int <= end_int:
                        return {
                            'ip': ip,
                            'country': location.country,
                            'region': location.region,
                            'city': location.city,
                            'isp': location.isp,
                            'latitude': location.latitude,
                            'longitude': location.longitude,
                            'location': f"{location.country} {location.region} {location.city}"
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
    
    def add_location(self, location: IPLocation) -> bool:
        """
        添加新的IP归属信息
        
        Args:
            location: IP归属信息对象
            
        Returns:
            添加成功返回True，失败返回False
        """
        try:
            self.locations.append(location)
            self.start_ips.append(self.ip_to_int(location.start_ip))
            
            # 重新排序
            sorted_pairs = sorted(zip(self.start_ips, self.locations))
            self.start_ips = [pair[0] for pair in sorted_pairs]
            self.locations = [pair[1] for pair in sorted_pairs]
            
            return True
            
        except Exception as e:
            print(f"添加IP归属信息失败: {e}")
            return False
    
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
        
        for location in self.locations:
            countries[location.country] = countries.get(location.country, 0) + 1
            isps[location.isp] = isps.get(location.isp, 0) + 1
        
        return {
            'total_records': len(self.locations),
            'countries': dict(sorted(countries.items(), key=lambda x: x[1], reverse=True)[:10]),
            'isps': dict(sorted(isps.items(), key=lambda x: x[1], reverse=True)[:10]),
            'database_file': self.db_file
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
    # 创建数据库实例
    db = IPLocationDatabase()
    
    # 测试单个IP查询
    print("=== 单个IP查询测试 ===")
    test_ips = ["8.8.8.8", "114.114.114.114", "180.76.76.76", "223.5.5.5", "192.168.1.1"]
    
    for ip in test_ips:
        result = db.query_ip(ip)
        print(f"IP {ip} 的归属信息: {result}")
    
    # 测试批量查询
    print("\n=== 批量IP查询测试 ===")
    batch_result = db.batch_query(test_ips)
    for ip, info in batch_result.items():
        print(f"IP {ip}: {info['location'] if info else '未找到归属信息'}")
    
    # 测试数据库统计
    print("\n=== 数据库统计信息 ===")
    stats = db.get_statistics()
    print(f"数据库统计: {json.dumps(stats, ensure_ascii=False, indent=2)}")
    
    # 测试IP格式验证
    print("\n=== IP格式验证测试 ===")
    test_ips = ["8.8.8.8", "256.1.1.1", "192.168.1.1", "abc.def.ghi.jkl"]
    for ip in test_ips:
        is_valid = db.validate_ip(ip)
        is_private = db.is_private_ip(ip) if is_valid else False
        print(f"IP {ip}: 格式{'正确' if is_valid else '错误'}, {'私有' if is_private else '公有'}")