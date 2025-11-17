#!/usr/bin/env python3
"""
IP数据库升级工具
提供多种IP数据库下载和转换方案
"""

import json
import os
import urllib.request
import urllib.parse
from typing import List, Dict, Any


class IPDatabaseUpdater:
    """IP数据库更新器"""
    
    def __init__(self):
        self.data_dir = "src"
        self.current_db_path = os.path.join(self.data_dir, "ip_location_data.json")
    
    def create_sample_enhanced_database(self):
        """创建增强版示例数据库（包含更多IP段）"""
        
        # 扩展的IP数据库，包含更多常用IP段
        enhanced_data = {
            "locations": [
                # 国内主要ISP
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
                    "isp": "Google DNS",
                    "latitude": 37.3861,
                    "longitude": -122.0839
                },
                {
                    "start_ip": "8.8.4.0",
                    "end_ip": "8.8.4.255",
                    "country": "美国",
                    "region": "加利福尼亚州",
                    "city": "山景城",
                    "isp": "Google DNS",
                    "latitude": 37.3861,
                    "longitude": -122.0839
                },
                # 中国电信
                {
                    "start_ip": "1.0.0.0",
                    "end_ip": "1.63.255.255",
                    "country": "中国",
                    "region": "全国",
                    "city": "多地",
                    "isp": "中国电信",
                    "latitude": 39.9042,
                    "longitude": 116.4074
                },
                # 中国联通
                {
                    "start_ip": "27.0.0.0",
                    "end_ip": "27.255.255.255",
                    "country": "中国",
                    "region": "全国",
                    "city": "多地",
                    "isp": "中国联通",
                    "latitude": 39.9042,
                    "longitude": 116.4074
                },
                # 中国移动
                {
                    "start_ip": "36.0.0.0",
                    "end_ip": "36.255.255.255",
                    "country": "中国",
                    "region": "全国",
                    "city": "多地",
                    "isp": "中国移动",
                    "latitude": 39.9042,
                    "longitude": 116.4074
                },
                # 教育网
                {
                    "start_ip": "59.64.0.0",
                    "end_ip": "59.79.255.255",
                    "country": "中国",
                    "region": "全国",
                    "city": "多地",
                    "isp": "中国教育网",
                    "latitude": 39.9042,
                    "longitude": 116.4074
                },
                # 阿里云
                {
                    "start_ip": "47.0.0.0",
                    "end_ip": "47.255.255.255",
                    "country": "中国",
                    "region": "全国",
                    "city": "多地",
                    "isp": "阿里云",
                    "latitude": 39.9042,
                    "longitude": 116.4074
                },
                # 腾讯云
                {
                    "start_ip": "101.32.0.0",
                    "end_ip": "101.47.255.255",
                    "country": "中国",
                    "region": "全国",
                    "city": "多地",
                    "isp": "腾讯云",
                    "latitude": 39.9042,
                    "longitude": 116.4074
                },
                # 华为云
                {
                    "start_ip": "114.114.0.0",
                    "end_ip": "114.114.255.255",
                    "country": "中国",
                    "region": "江苏省",
                    "city": "南京市",
                    "isp": "南京信风/华为云",
                    "latitude": 32.0603,
                    "longitude": 118.7969
                },
                # 百度云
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
                # 阿里巴巴
                {
                    "start_ip": "223.5.5.0",
                    "end_ip": "223.5.5.255",
                    "country": "中国",
                    "region": "浙江省",
                    "city": "杭州市",
                    "isp": "阿里巴巴",
                    "latitude": 30.2741,
                    "longitude": 120.1551
                },
                # Cloudflare
                {
                    "start_ip": "104.16.0.0",
                    "end_ip": "104.31.255.255",
                    "country": "美国",
                    "region": "加利福尼亚州",
                    "city": "旧金山",
                    "isp": "Cloudflare",
                    "latitude": 37.7749,
                    "longitude": -122.4194
                },
                # 微软Azure
                {
                    "start_ip": "13.0.0.0",
                    "end_ip": "13.255.255.255",
                    "country": "美国",
                    "region": "华盛顿州",
                    "city": "西雅图",
                    "isp": "微软Azure",
                    "latitude": 47.6062,
                    "longitude": -122.3321
                },
                # 亚马逊AWS
                {
                    "start_ip": "52.0.0.0",
                    "end_ip": "52.255.255.255",
                    "country": "美国",
                    "region": "弗吉尼亚州",
                    "city": "阿什本",
                    "isp": "亚马逊AWS",
                    "latitude": 39.0438,
                    "longitude": -77.4871
                }
            ]
        }
        
        # 保存增强版数据库
        output_path = os.path.join(self.data_dir, "ip_location_data_enhanced.json")
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(enhanced_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 增强版IP数据库已创建: {output_path}")
        print(f"📊 包含 {len(enhanced_data['locations'])} 个IP段")
        return output_path
    
    def download_maxmind_geolite2_guide(self):
        """提供MaxMind GeoLite2下载指南"""
        
        guide = """
🌐 MaxMind GeoLite2 免费IP数据库下载指南

📋 下载步骤:
1. 访问 https://www.maxmind.com/en/geolite2/signup
2. 注册免费账号（需要提供邮箱）
3. 登录后访问 https://www.maxmind.com/en/accounts/current/geoip/downloads
4. 下载 GeoLite2-City.mmdb（城市级精度）
5. 文件大小约60MB，包含全球IP归属信息

🔧 使用说明:
- 格式：MMDB (MaxMind DB二进制格式)
- 更新：每月更新一次
- 精度：城市级别，准确率约85%
- 语言：英文位置信息

💡 集成建议:
需要安装 maxminddb 库: pip install maxminddb
        """
        
        print(guide)
        return guide
    
    def download_chunzhen_guide(self):
        """提供纯真IP数据库下载指南"""
        
        guide = """
🇨🇳 纯真IP数据库下载指南（中文推荐）

📋 下载地址:
- 官方地址: http://www.cz88.net/soft/Network/1.html
- 备用地址: https://www.ddooo.com/softdown/2074.htm
- 文件大小: 约24MB（2024最新版）

🔧 特点:
- ✅ 专注中国IP，覆盖最全面
- ✅ 中文位置信息，包含省市县
- ✅ 包含ISP信息（电信、联通、移动等）
- ✅ 定期更新，准确率高
- ✅ 免费使用

📊 数据格式:
- 主要提供TXT格式
- 需要转换处理为JSON格式
- 包含字段：IP段、国家、省市、运营商

💡 适用场景:
- 主要面向中国用户的应用
- 需要中文位置信息的场景
- 对国内IP精度要求高的场景
        """
        
        print(guide)
        return guide
    
    def convert_chunzhen_to_json(self, txt_file_path: str):
        """将纯真IP数据库转换为JSON格式"""
        
        if not os.path.exists(txt_file_path):
            print(f"❌ 文件不存在: {txt_file_path}")
            return None
        
        try:
            locations = []
            
            with open(txt_file_path, 'r', encoding='gbk') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    
                    # 解析纯真IP格式：起始IP 结束IP 位置信息
                    parts = line.split()
                    if len(parts) < 3:
                        continue
                    
                    start_ip = parts[0]
                    end_ip = parts[1]
                    location_info = ' '.join(parts[2:])
                    
                    # 解析位置信息（假设格式：国家 地区 城市 ISP）
                    location_parts = location_info.split()
                    country = location_parts[0] if location_parts else "未知"
                    region = location_parts[1] if len(location_parts) > 1 else "未知"
                    city = location_parts[2] if len(location_parts) > 2 else "未知"
                    isp = location_parts[-1] if len(location_parts) > 3 else "未知"
                    
                    locations.append({
                        "start_ip": start_ip,
                        "end_ip": end_ip,
                        "country": country,
                        "region": region,
                        "city": city,
                        "isp": isp,
                        "latitude": 39.9042,  # 默认北京坐标
                        "longitude": 116.4074
                    })
            
            # 保存转换后的JSON
            json_data = {"locations": locations}
            output_path = os.path.join(self.data_dir, "chunzhen_ip_data.json")
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(json_data, f, ensure_ascii=False, indent=2)
            
            print(f"✅ 转换完成: {output_path}")
            print(f"📊 共转换 {len(locations)} 条IP记录")
            return output_path
            
        except Exception as e:
            print(f"❌ 转换失败: {e}")
            return None
    
    def create_ip2region_database(self):
        """创建IP2Region格式数据库"""
        
        # 这是一个简化的IP2Region实现
        ip2region_data = {
            "version": "v2.0",
            "total_blocks": 0,
            "regions": {}
        }
        
        # 添加一些示例数据
        sample_ips = [
            ("1.0.0.0", "1.0.0.255", "澳大利亚|昆士兰州|布里斯班|Cloudflare"),
            ("8.8.8.0", "8.8.8.255", "美国|加利福尼亚州|山景城|Google"),
            ("114.114.0.0", "114.114.255.255", "中国|江苏省|南京市|南京信风"),
            ("180.76.0.0", "180.76.255.255", "中国|北京市|北京市|百度"),
            ("223.5.5.0", "223.5.5.255", "中国|浙江省|杭州市|阿里巴巴"),
        ]
        
        for start_ip, end_ip, region_info in sample_ips:
            ip2region_data["regions"][f"{start_ip}-{end_ip}"] = region_info
        
        ip2region_data["total_blocks"] = len(sample_ips)
        
        output_path = os.path.join(self.data_dir, "ip2region_data.json")
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(ip2region_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ IP2Region数据库已创建: {output_path}")
        return output_path
    
    def print_usage_guide(self):
        """打印使用指南"""
        
        guide = """
📖 IP数据库升级使用指南

🎯 推荐方案（按优先级）：

1️⃣ 纯真IP数据库（中文场景推荐）
   - 下载：访问提供的下载地址获取最新版
   - 转换：使用 convert_chunzhen_to_json() 方法转换
   - 优点：中文位置信息，国内IP最全面

2️⃣ MaxMind GeoLite2（国际场景推荐）
   - 下载：注册MaxMind账号后免费下载
   - 格式：MMDB二进制格式
   - 优点：全球覆盖，定期更新，准确率高

3️⃣ 增强版示例数据库（快速测试）
   - 创建：使用 create_sample_enhanced_database()
   - 包含：主要ISP和云服务商IP段
   - 适用：开发和测试阶段

🔧 集成步骤：
1. 选择合适的数据库方案
2. 下载或创建数据库文件
3. 修改配置文件指向新数据库
4. 重启MCP服务器

📊 数据库大小对比：
- 示例数据库：~5KB（5条记录）
- 增强版示例：~10KB（15条记录）
- 纯真IP库：~24MB（完整中国IP）
- GeoLite2-City：~60MB（全球城市级）
        """
        
        print(guide)
        return guide


def main():
    """主函数"""
    
    updater = IPDatabaseUpdater()
    
    print("🚀 IP数据库升级工具")
    print("=" * 50)
    
    while True:
        print("\n📋 可选操作:")
        print("1. 创建增强版示例数据库")
        print("2. 查看MaxMind GeoLite2下载指南")
        print("3. 查看纯真IP数据库下载指南")
        print("4. 转换纯真IP数据库为JSON")
        print("5. 创建IP2Region数据库")
        print("6. 查看使用指南")
        print("0. 退出")
        
        choice = input("\n请选择操作 (0-6): ").strip()
        
        if choice == "0":
            print("👋 再见！")
            break
        elif choice == "1":
            updater.create_sample_enhanced_database()
        elif choice == "2":
            updater.download_maxmind_geolite2_guide()
        elif choice == "3":
            updater.download_chunzhen_guide()
        elif choice == "4":
            txt_path = input("请输入纯真IP数据库TXT文件路径: ").strip()
            if txt_path:
                updater.convert_chunzhen_to_json(txt_path)
        elif choice == "5":
            updater.create_ip2region_database()
        elif choice == "6":
            updater.print_usage_guide()
        else:
            print("❌ 无效选择，请重新输入")


if __name__ == "__main__":
    main()