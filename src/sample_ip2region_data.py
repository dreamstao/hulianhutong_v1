"""
IP2Region 示例数据库文件生成器
用于创建测试用的IP2Region数据库文件
"""

import json
import os


def create_sample_xdb_file():
    """创建示例的XDB格式数据库文件"""
    # XDB格式是二进制格式，这里我们创建一个包含示例数据的文件
    sample_data = b"IP2RegionXDB\x00\x01\x00\x00"
    
    # 添加一些示例IP段数据
    sample_entries = [
        ("1.0.0.0", "1.0.0.255", "澳大利亚|昆士兰州|布里斯班|Cloudflare"),
        ("8.8.8.0", "8.8.8.255", "美国|加利福尼亚州|山景城|Google"),
        ("1.1.1.0", "1.1.1.255", "美国|加利福尼亚州|旧金山|Cloudflare"),
        ("114.114.0.0", "114.114.255.255", "中国|江苏省|南京市|南京信风"),
        ("180.76.0.0", "180.76.255.255", "中国|北京市|北京市|百度"),
        ("223.5.5.0", "223.5.5.255", "中国|浙江省|杭州市|阿里巴巴"),
        ("119.29.29.0", "119.29.29.255", "中国|广东省|深圳市|腾讯"),
        ("182.254.116.0", "182.254.116.255", "中国|广东省|深圳市|腾讯"),
    ]
    
    # 构建二进制数据（简化的XDB格式）
    xdb_data = bytearray()
    xdb_data.extend(b"IP2RegionXDB")  # 文件头
    xdb_data.extend(b"\x00\x01\x00\x00")  # 版本信息
    xdb_data.extend(len(sample_entries).to_bytes(4, 'big'))  # 条目数量
    
    for start_ip, end_ip, location in sample_entries:
        # 简化的IP段存储格式
        start_parts = [int(x) for x in start_ip.split('.')]
        end_parts = [int(x) for x in end_ip.split('.')]
        
        xdb_data.extend(bytes(start_parts))
        xdb_data.extend(bytes(end_parts))
        xdb_data.extend(location.encode('utf-8'))
        xdb_data.extend(b'\x00')  # 字符串结束符
    
    # 写入文件
    xdb_file = os.path.join(os.path.dirname(__file__), 'ip2region.xdb')
    with open(xdb_file, 'wb') as f:
        f.write(xdb_data)
    
    print(f"✅ 创建示例XDB数据库文件成功: {xdb_file}")
    print(f"📊 文件大小: {len(xdb_data)} 字节")
    return xdb_file


def create_sample_db_file():
    """创建示例的DB格式数据库文件"""
    # DB格式是旧的二进制格式，这里我们创建一个简化的版本
    sample_data = b"IP2RegionDB\x00\x01\x00\x00"
    
    # 添加一些示例IP段数据（IPv4 only）
    sample_entries = [
        ("8.8.8.0", "8.8.8.255", "美国|加利福尼亚州|山景城|Google"),
        ("114.114.0.0", "114.114.255.255", "中国|江苏省|南京市|南京信风"),
        ("180.76.0.0", "180.76.255.255", "中国|北京市|北京市|百度"),
        ("223.5.5.0", "223.5.5.255", "中国|浙江省|杭州市|阿里巴巴"),
        ("119.29.29.0", "119.29.29.255", "中国|广东省|深圳市|腾讯"),
    ]
    
    # 构建二进制数据（简化的DB格式）
    db_data = bytearray()
    db_data.extend(b"IP2RegionDB")  # 文件头
    db_data.extend(b"\x00\x01\x00\x00")  # 版本信息
    db_data.extend(len(sample_entries).to_bytes(4, 'big'))  # 条目数量
    
    for start_ip, end_ip, location in sample_entries:
        # 简化的IP段存储格式
        start_int = ip_to_int(start_ip)
        end_int = ip_to_int(end_ip)
        
        db_data.extend(start_int.to_bytes(4, 'big'))
        db_data.extend(end_int.to_bytes(4, 'big'))
        db_data.extend(location.encode('utf-8'))
        db_data.extend(b'\x00')  # 字符串结束符
    
    # 写入文件
    db_file = os.path.join(os.path.dirname(__file__), 'ip2region.db')
    with open(db_file, 'wb') as f:
        f.write(db_data)
    
    print(f"✅ 创建示例DB数据库文件成功: {db_file}")
    print(f"📊 文件大小: {len(db_data)} 字节")
    return db_file


def create_sample_merge_txt():
    """创建示例的IP合并文本文件"""
    # 创建示例的IP段合并数据
    merge_data = """# IP2Region IP合并数据文件
# 格式: 起始IP\t结束IP\t国家\t地区\t城市\tISP

1.0.0.0\t1.0.0.255\t澳大利亚\t昆士兰州\t布里斯班\tCloudflare
8.8.8.0\t8.8.8.255\t美国\t加利福尼亚州\t山景城\tGoogle
1.1.1.0\t1.1.1.255\t美国\t加利福尼亚州\t旧金山\tCloudflare
114.114.0.0\t114.114.255.255\t中国\t江苏省\t南京市\t南京信风
180.76.0.0\t180.76.255.255\t中国\t北京市\t北京市\t百度
223.5.5.0\t223.5.5.255\t中国\t浙江省\t杭州市\t阿里巴巴
119.29.29.0\t119.29.29.255\t中国\t广东省\t深圳市\t腾讯
182.254.116.0\t182.254.116.255\t中国\t广东省\t深圳市\t腾讯
"""
    
    # 写入文件
    merge_file = os.path.join(os.path.dirname(__file__), 'ip.merge.txt')
    with open(merge_file, 'w', encoding='utf-8') as f:
        f.write(merge_data)
    
    print(f"✅ 创建示例IP合并文本文件成功: {merge_file}")
    print(f"📊 文件大小: {len(merge_data.encode('utf-8'))} 字节")
    return merge_file


def ip_to_int(ip: str) -> int:
    """将IP地址转换为整数"""
    parts = [int(x) for x in ip.split('.')]
    return (parts[0] << 24) | (parts[1] << 16) | (parts[2] << 8) | parts[3]


def create_all_sample_files():
    """创建所有示例文件"""
    print("🚀 开始创建IP2Region示例数据库文件...")
    print("=" * 60)
    
    try:
        # 创建XDB文件
        xdb_file = create_sample_xdb_file()
        print()
        
        # 创建DB文件
        db_file = create_sample_db_file()
        print()
        
        # 创建合并文本文件
        merge_file = create_sample_merge_txt()
        print()
        
        print("🎉 所有示例文件创建完成！")
        print(f"📁 XDB文件: {xdb_file}")
        print(f"📁 DB文件: {db_file}")
        print(f"📁 合并文本: {merge_file}")
        
        return True
        
    except Exception as e:
        print(f"❌ 创建示例文件失败: {e}")
        return False


if __name__ == "__main__":
    create_all_sample_files()