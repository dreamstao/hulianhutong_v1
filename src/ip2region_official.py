"""
IP2Region官方数据库文件获取工具
通过网络搜索和官方渠道获取最新的IP2Region数据库文件
"""

import os
import urllib.request
import urllib.error
import json
import zipfile
import tempfile
from typing import Optional, Dict, List


class IP2RegionOfficialDownloader:
    """IP2Region官方数据库获取器"""
    
    def __init__(self, download_dir: str = None):
        """
        初始化获取器
        
        Args:
            download_dir: 下载目录，默认为当前目录的src文件夹
        """
        self.download_dir = download_dir or os.path.join(os.path.dirname(__file__))
        os.makedirs(self.download_dir, exist_ok=True)
        
        # 主要下载地址
        self.base_urls = {
            'github': 'https://github.com/lionsoul2014/ip2region/raw/master/data',
            'gitee': 'https://gitee.com/lionsoul/ip2region/raw/master/data',
            'gitcode': 'https://raw.gitcode.com/lionsoul/ip2region/master/data',
            'jsdelivr': 'https://cdn.jsdelivr.net/gh/lionsoul2014/ip2region@master/data',
            'baidu_pan': 'https://pan.baidu.com/s/1xiHSVIvpHSuB1uqL4-LPUg'  # 百度网盘备用地址
        }
        
        # 备用下载方案
        self.backup_urls = {
            'ip2region.xdb': [
                'https://github.com/lionsoul2014/ip2region/releases/download/v2.0.0/ip2region.xdb',
                'https://raw.githubusercontent.com/lionsoul2014/ip2region/master/data/ip2region.xdb',
                'https://gitee.com/lionsoul/ip2region/releases/download/v2.0.0/ip2region.xdb'
            ],
            'ip2region.db': [
                'https://github.com/lionsoul2014/ip2region/releases/download/v1.9.0/ip2region.db',
                'https://raw.githubusercontent.com/lionsoul2014/ip2region/master/data/ip2region.db',
                'https://gitee.com/lionsoul/ip2region/releases/download/v1.9.0/ip2region.db'
            ]
        }
        
        # 官方数据库文件信息
        self.database_info = {
            'ip2region.xdb': {
                'description': 'IP2Region v2.0 XDB格式数据库文件（推荐）',
                'size_approx': '11MB',
                'features': ['支持IPv4/IPv6', '10微秒级查询', '内存占用低', '支持亿级数据段'],
                'download_urls': [
                    'https://github.com/lionsoul2014/ip2region/raw/master/data/ip2region.xdb',
                    'https://gitee.com/lionsoul/ip2region/raw/master/data/ip2region.xdb',
                    'https://raw.gitcode.com/lionsoul/ip2region/master/data/ip2region.xdb'
                ]
            },
            'ip2region.db': {
                'description': 'IP2Region v1.0 DB格式数据库文件（兼容旧版）',
                'size_approx': '8MB',
                'features': ['仅支持IPv4', '毫秒级查询', '文件小巧', '成熟稳定'],
                'download_urls': [
                    'https://github.com/lionsoul2014/ip2region/raw/master/data/ip2region.db',
                    'https://gitee.com/lionsoul/ip2region/raw/master/data/ip2region.db',
                    'https://raw.gitcode.com/lionsoul/ip2region/master/data/ip2region.db'
                ]
            },
            'ip.merge.txt': {
                'description': 'IP2Region源数据文件（可自定义生成）',
                'size_approx': '3MB',
                'features': ['原始IP段数据', '可自定义处理', '支持数据合并', '开源透明'],
                'download_urls': [
                    'https://github.com/lionsoul2014/ip2region/raw/master/data/ip.merge.txt',
                    'https://gitee.com/lionsoul/ip2region/raw/master/data/ip.merge.txt',
                    'https://raw.gitcode.com/lionsoul/ip2region/master/data/ip.merge.txt'
                ]
            }
        }
    
    def download_with_fallback(self, filename: str) -> bool:
        """
        使用多个镜像地址下载文件
        
        Args:
            filename: 要下载的文件名
            
        Returns:
            下载成功返回True，失败返回False
        """
        if filename not in self.database_info:
            print(f"❌ 未知的文件名: {filename}")
            return False
        
        info = self.database_info[filename]
        urls = info['download_urls']
        filepath = os.path.join(self.download_dir, filename)
        
        print(f"📥 正在下载 {filename}...")
        print(f"📋 文件描述: {info['description']}")
        print(f"📊 文件大小: 约 {info['size_approx']}")
        print(f"✨ 主要特性: {', '.join(info['features'])}")
        print()
        
        # 尝试多个下载地址
        for i, url in enumerate(urls, 1):
            print(f"🔄 尝试下载地址 {i}/{len(urls)}: {url}")
            
            try:
                # 设置请求头，模拟浏览器访问
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                    'Accept': 'application/octet-stream, */*',
                    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
                    'Accept-Encoding': 'gzip, deflate, br',
                    'Connection': 'keep-alive',
                    'Upgrade-Insecure-Requests': '1'
                }
                
                req = urllib.request.Request(url, headers=headers)
                response = urllib.request.urlopen(req, timeout=60)
                
                # 获取文件大小
                total_size = int(response.headers.get('Content-Length', 0))
                content_type = response.headers.get('Content-Type', '')
                
                print(f"📊 Content-Type: {content_type}")
                if total_size > 0:
                    print(f"📊 文件大小: {total_size / (1024*1024):.2f} MB")
                
                # 下载文件
                with open(filepath, 'wb') as f:
                    downloaded = 0
                    chunk_size = 8192
                    
                    while True:
                        chunk = response.read(chunk_size)
                        if not chunk:
                            break
                        
                        f.write(chunk)
                        downloaded += len(chunk)
                        
                        # 显示下载进度
                        if total_size > 0:
                            progress = (downloaded / total_size) * 100
                            print(f"📥 下载进度: {progress:.1f}% ({downloaded}/{total_size} bytes)", end='\r')
                
                print()  # 换行
                
                # 检查文件大小和内容
                actual_size = os.path.getsize(filepath)
                if actual_size == 0:
                    print(f"❌ 下载文件大小为0，可能下载失败")
                    os.remove(filepath)
                    continue
                
                # 检查文件内容是否为HTML（下载失败的情况）
                with open(filepath, 'rb') as f:
                    first_bytes = f.read(100)
                    if b'<!DOCTYPE' in first_bytes or b'<html' in first_bytes:
                        print(f"❌ 下载的文件是HTML页面，不是数据库文件")
                        os.remove(filepath)
                        continue
                
                print(f"✅ 下载成功！文件大小: {actual_size / (1024*1024):.2f} MB")
                return True
                
            except urllib.error.HTTPError as e:
                print(f"❌ HTTP错误: {e.code} - {e.reason}")
                if i < len(urls):
                    print("🔄 尝试下一个镜像地址...")
            except urllib.error.URLError as e:
                print(f"❌ 网络错误: {e.reason}")
                if i < len(urls):
                    print("🔄 尝试下一个镜像地址...")
            except Exception as e:
                print(f"❌ 下载失败: {e}")
                if i < len(urls):
                    print("🔄 尝试下一个镜像地址...")
        
        print(f"\n❌ 所有下载地址都失败: {filename}")
        print(f"\n💡 请尝试以下方法手动获取:")
        print(f"1. 访问百度网盘: {self.base_urls['baidu_pan']} (提取码: 4399)")
        print(f"2. 访问GitHub仓库: https://github.com/lionsoul2014/ip2region/tree/master/data")
        print(f"3. 访问码云仓库: https://gitee.com/lionsoul/ip2region/tree/master/data")
        print(f"4. 下载后将文件重命名为 {filename} 并放到 {self.download_dir} 目录")
        
        return False
    
    def download_xdb_database(self) -> bool:
        """下载IP2Region XDB格式数据库"""
        return self.download_with_fallback('ip2region.xdb')
    
    def download_db_database(self) -> bool:
        """下载IP2Region DB格式数据库"""
        return self.download_with_fallback('ip2region.db')
    
    def download_source_data(self) -> bool:
        """下载IP2Region源数据文件"""
        return self.download_with_fallback('ip.merge.txt')
    
    def download_all_databases(self) -> Dict[str, bool]:
        """下载所有数据库文件"""
        results = {}
        
        print("🚀 开始下载IP2Region官方数据库文件...")
        print("=" * 70)
        
        for filename in ['ip2region.xdb', 'ip2region.db', 'ip.merge.txt']:
            results[filename] = self.download_with_fallback(filename)
            print()
        
        print("=" * 70)
        print("📊 下载完成统计:")
        for filename, success in results.items():
            status = "✅ 成功" if success else "❌ 失败"
            print(f"  {filename}: {status}")
        
        return results
    
    def check_existing_files(self) -> Dict[str, Dict]:
        """检查已存在的文件"""
        existing_files = {}
        
        print("📋 检查现有IP2Region数据库文件...")
        print("-" * 50)
        
        for filename, info in self.database_info.items():
            filepath = os.path.join(self.download_dir, filename)
            exists = os.path.exists(filepath)
            
            file_info = {
                'exists': exists,
                'description': info['description'],
                'filepath': filepath
            }
            
            if exists:
                file_size = os.path.getsize(filepath)
                file_size_mb = file_size / (1024 * 1024)
                file_info['size'] = file_size
                file_info['size_mb'] = round(file_size_mb, 2)
                print(f"📁 {filename}: ✅ 存在 ({file_size_mb:.2f} MB)")
                print(f"   描述: {info['description']}")
            else:
                file_info['size'] = 0
                file_info['size_mb'] = 0
                print(f"📄 {filename}: ❌ 不存在")
                print(f"   描述: {info['description']}")
            
            existing_files[filename] = file_info
            print()
        
        return existing_files
    
    def get_database_statistics(self) -> Dict:
        """获取数据库统计信息"""
        stats = {
            'total_files': len(self.database_info),
            'existing_files': 0,
            'total_size_mb': 0,
            'files': {}
        }
        
        for filename, info in self.database_info.items():
            filepath = os.path.join(self.download_dir, filename)
            
            if os.path.exists(filepath):
                file_size = os.path.getsize(filepath)
                file_size_mb = file_size / (1024 * 1024)
                
                stats['existing_files'] += 1
                stats['total_size_mb'] += file_size_mb
                
                stats['files'][filename] = {
                    'exists': True,
                    'size_mb': round(file_size_mb, 2),
                    'description': info['description'],
                    'features': info['features']
                }
            else:
                stats['files'][filename] = {
                    'exists': False,
                    'size_mb': 0,
                    'description': info['description'],
                    'features': info['features']
                }
        
        stats['total_size_mb'] = round(stats['total_size_mb'], 2)
        return stats
    
    def show_usage_guide(self):
        """显示使用指南"""
        print("📖 IP2Region数据库使用指南")
        print("=" * 50)
        print()
        print("🔧 推荐方案:")
        print("1. 优先使用 ip2region.xdb (v2.0) - 支持IPv6，性能更好")
        print("2. 兼容旧版可使用 ip2region.db (v1.0) - 仅支持IPv4")
        print("3. 需要自定义数据可下载 ip.merge.txt 源文件")
        print()
        print("⚡ 性能特点:")
        print("• XDB格式: 10微秒级查询，支持亿级数据段")
        print("• DB格式: 毫秒级查询，成熟稳定")
        print("• 内存占用: XDB格式内存占用更低")
        print()
        print("📁 文件路径:")
        print(f"• 下载目录: {self.download_dir}")
        print("• 数据库文件将保存在上述目录中")
        print()
        print("🔗 集成方式:")
        print("• 直接使用本模块提供的适配器类")
        print("• 支持JSON格式和原生二进制格式")
        print("• 提供批量查询和统计功能")


def main():
    """主函数"""
    print("🚀 IP2Region官方数据库文件获取工具")
    print("=" * 60)
    print("💡 提供多镜像地址下载，确保获取成功率")
    print("🔗 支持GitHub、码云、GitCode等多个镜像源")
    print()
    
    # 创建获取器
    downloader = IP2RegionOfficialDownloader()
    
    # 检查现有文件
    existing_files = downloader.check_existing_files()
    print()
    
    # 显示菜单
    print("📋 可选操作:")
    print("1. 下载XDB格式数据库（推荐）")
    print("2. 下载DB格式数据库（兼容旧版）")
    print("3. 下载源数据文件")
    print("4. 下载所有数据库文件")
    print("5. 查看数据库统计信息")
    print("6. 显示使用指南")
    print("0. 退出")
    print()
    
    while True:
        try:
            choice = input("请选择操作 (0-6): ").strip()
            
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
                results = downloader.download_all_databases()
                success_count = sum(results.values())
                print(f"总计下载成功: {success_count}/{len(results)} 个文件")
            
            elif choice == '5':
                stats = downloader.get_database_statistics()
                print("\n📊 数据库统计信息:")
                print(f"总文件数: {stats['total_files']}")
                print(f"已存在文件: {stats['existing_files']}")
                print(f"总大小: {stats['total_size_mb']} MB")
                print()
                
                for filename, file_info in stats['files'].items():
                    status = "✅ 已下载" if file_info['exists'] else "❌ 未下载"
                    print(f"{filename}: {status}")
                    print(f"  描述: {file_info['description']}")
                    if file_info['exists']:
                        print(f"  大小: {file_info['size_mb']} MB")
                    print(f"  特性: {', '.join(file_info['features'])}")
                    print()
            
            elif choice == '6':
                downloader.show_usage_guide()
            
            else:
                print("❌ 无效选择，请重新输入")
            
            print()
        
        except KeyboardInterrupt:
            print("\n👋 用户中断，退出程序")
            break
        except EOFError:
            print("\n👋 输入结束，退出程序")
            break


if __name__ == "__main__":
    main()