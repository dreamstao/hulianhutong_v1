"""
IP2Region官方数据库下载工具
用于下载和管理IP2Region官方数据库文件
"""

import os
import urllib.request
import urllib.error
import json
from typing import Optional, Dict


class IP2RegionDownloader:
    """IP2Region数据库下载器"""
    
    def __init__(self, download_dir: str = None):
        """
        初始化下载器
        
        Args:
            download_dir: 下载目录，默认为当前目录的src文件夹
        """
        self.download_dir = download_dir or os.path.join(os.path.dirname(__file__), 'src')
        os.makedirs(self.download_dir, exist_ok=True)
        
        # IP2Region官方资源 - 使用GitHub官方地址
        self.official_resources = {
            'xdb': {
                'url': 'https://github.com/lionsoul2014/ip2region/raw/master/data/ip2region.xdb',
                'filename': 'ip2region.xdb',
                'description': 'IP2Region二进制数据库文件'
            },
            'db': {
                'url': 'https://github.com/lionsoul2014/ip2region/raw/master/data/ip2region.db',
                'filename': 'ip2region.db',
                'description': 'IP2Region旧版数据库文件'
            },
            'source': {
                'url': 'https://github.com/lionsoul2014/ip2region/raw/master/data/ip.merge.txt',
                'filename': 'ip.merge.txt',
                'description': 'IP2Region源数据文件'
            }
        }
    
    def download_file(self, url: str, filename: str, description: str = "") -> bool:
        """
        下载文件
        
        Args:
            url: 下载URL
            filename: 保存的文件名
            description: 文件描述
            
        Returns:
            下载成功返回True，失败返回False
        """
        try:
            filepath = os.path.join(self.download_dir, filename)
            
            print(f"正在下载 {description or filename}...")
            print(f"来源: {url}")
            print(f"目标: {filepath}")
            
            # 下载文件
            urllib.request.urlretrieve(url, filepath)
            
            # 检查文件大小
            file_size = os.path.getsize(filepath)
            file_size_mb = file_size / (1024 * 1024)
            
            print(f"✅ 下载成功！文件大小: {file_size_mb:.2f} MB")
            return True
            
        except urllib.error.HTTPError as e:
            print(f"❌ HTTP错误: {e.code} - {e.reason}")
            return False
        except urllib.error.URLError as e:
            print(f"❌ 网络错误: {e.reason}")
            return False
        except Exception as e:
            print(f"❌ 下载失败: {e}")
            return False
    
    def download_xdb_database(self) -> bool:
        """
        下载IP2Region XDB格式数据库
        
        Returns:
            下载成功返回True，失败返回False
        """
        resource = self.official_resources['xdb']
        return self.download_file(
            resource['url'],
            resource['filename'],
            resource['description']
        )
    
    def download_db_database(self) -> bool:
        """
        下载IP2Region DB格式数据库
        
        Returns:
            下载成功返回True，失败返回False
        """
        resource = self.official_resources['db']
        return self.download_file(
            resource['url'],
            resource['filename'],
            resource['description']
        )
    
    def download_source_data(self) -> bool:
        """
        下载IP2Region源数据文件
        
        Returns:
            下载成功返回True，失败返回False
        """
        resource = self.official_resources['source']
        return self.download_file(
            resource['url'],
            resource['filename'],
            resource['description']
        )
    
    def download_all(self) -> Dict[str, bool]:
        """
        下载所有官方资源
        
        Returns:
            各资源下载结果字典
        """
        results = {}
        
        print("🚀 开始下载IP2Region官方数据库资源...")
        print("=" * 60)
        
        # 下载XDB格式数据库
        results['xdb'] = self.download_xdb_database()
        print()
        
        # 下载DB格式数据库
        results['db'] = self.download_db_database()
        print()
        
        # 下载源数据文件
        results['source'] = self.download_source_data()
        print()
        
        print("=" * 60)
        print("📊 下载完成统计:")
        for resource, success in results.items():
            status = "✅ 成功" if success else "❌ 失败"
            print(f"  {resource.upper()}: {status}")
        
        return results
    
    def check_existing_files(self) -> Dict[str, bool]:
        """
        检查已存在的文件
        
        Returns:
            文件存在状态字典
        """
        existing_files = {}
        
        for resource_name, resource_info in self.official_resources.items():
            filepath = os.path.join(self.download_dir, resource_info['filename'])
            exists = os.path.exists(filepath)
            existing_files[resource_name] = exists
            
            if exists:
                file_size = os.path.getsize(filepath)
                file_size_mb = file_size / (1024 * 1024)
                print(f"📁 {resource_info['filename']}: 存在 ({file_size_mb:.2f} MB)")
            else:
                print(f"📄 {resource_info['filename']}: 不存在")
        
        return existing_files
    
    def get_database_info(self) -> Dict:
        """
        获取数据库文件信息
        
        Returns:
            数据库信息字典
        """
        info = {
            'download_dir': self.download_dir,
            'files': {}
        }
        
        for resource_name, resource_info in self.official_resources.items():
            filepath = os.path.join(self.download_dir, resource_info['filename'])
            
            if os.path.exists(filepath):
                file_size = os.path.getsize(filepath)
                info['files'][resource_name] = {
                    'filename': resource_info['filename'],
                    'size': file_size,
                    'size_mb': round(file_size / (1024 * 1024), 2),
                    'description': resource_info['description'],
                    'path': filepath
                }
            else:
                info['files'][resource_name] = {
                    'filename': resource_info['filename'],
                    'size': 0,
                    'size_mb': 0,
                    'description': resource_info['description'],
                    'path': filepath,
                    'status': 'missing'
                }
        
        return info


def main():
    """主函数"""
    print("🚀 IP2Region官方数据库下载工具")
    print("=" * 50)
    
    # 创建下载器
    downloader = IP2RegionDownloader()
    
    # 检查现有文件
    print("📋 检查现有文件...")
    existing = downloader.check_existing_files()
    print()
    
    # 显示菜单
    print("📋 可选操作:")
    print("1. 下载XDB格式数据库（推荐）")
    print("2. 下载DB格式数据库（兼容旧版）")
    print("3. 下载源数据文件")
    print("4. 下载所有官方资源")
    print("5. 查看数据库信息")
    print("0. 退出")
    print()
    
    while True:
        choice = input("请选择操作 (0-5): ").strip()
        
        if choice == '0':
            print("👋 再见！")
            break
        
        elif choice == '1':
            success = downloader.download_xdb_database()
            print(f"XDB数据库下载{'成功' if success else '失败'}")
        
        elif choice == '2':
            success = downloader.download_db_database()
            print(f"DB数据库下载{'成功' if success else '失败'}")
        
        elif choice == '3':
            success = downloader.download_source_data()
            print(f"源数据文件下载{'成功' if success else '失败'}")
        
        elif choice == '4':
            results = downloader.download_all()
            success_count = sum(results.values())
            print(f"总计下载成功: {success_count}/{len(results)} 个文件")
        
        elif choice == '5':
            info = downloader.get_database_info()
            print("\n📊 数据库文件信息:")
            print(f"下载目录: {info['download_dir']}")
            print()
            
            for resource_name, file_info in info['files'].items():
                print(f"📁 {resource_name.upper()}:")
                print(f"  文件: {file_info['filename']}")
                print(f"  描述: {file_info['description']}")
                
                if 'status' in file_info and file_info['status'] == 'missing':
                    print(f"  状态: ❌ 不存在")
                else:
                    print(f"  大小: {file_info['size_mb']} MB")
                    print(f"  路径: {file_info['path']}")
                print()
        
        else:
            print("❌ 无效选择，请重新输入")
        
        print()


if __name__ == "__main__":
    main()