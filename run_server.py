#!/usr/bin/env python3
"""
网络互联互通诊断MCP服务启动脚本
提供便捷的启动、测试和配置管理功能
"""

import argparse
import sys
import os
import json
import subprocess
from pathlib import Path

# 添加src目录到Python路径
current_dir = Path(__file__).parent
src_dir = current_dir / "src"
sys.path.insert(0, str(src_dir))

from src.main_server import NetworkDiagnosticMCPServer
from config import ConfigManager


def check_dependencies():
    """检查依赖包是否安装"""
    try:
        import mcp
        import dns
        return True
    except ImportError as e:
        print(f"依赖包缺失: {e}")
        print("请运行: pip install -r requirements.txt")
        return False


def install_dependencies():
    """安装依赖包"""
    print("正在安装依赖包...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("依赖包安装完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"依赖包安装失败: {e}")
        return False


def test_network_modules():
    """测试网络模块"""
    print("正在测试网络模块...")
    try:
        from network_tools import NetworkTools
        from ip_location_db import IPLocationDatabase
        
        # 测试网络工具
        tools = NetworkTools()
        dns_result = tools.dns_lookup("baidu.com")
        if dns_result["status"] == "success":
            print("✓ DNS解析模块正常")
        else:
            print("✗ DNS解析模块异常")
            return False
        
        # 测试IP归属数据库
        ip_db = IPLocationDatabase()
        if ip_db.is_loaded:
            print("✓ IP归属数据库模块正常")
        else:
            print("✗ IP归属数据库模块异常")
            return False
        
        return True
        
    except Exception as e:
        print(f"网络模块测试失败: {e}")
        return False


def start_server():
    """启动MCP服务器"""
    print("正在启动网络互联互通诊断MCP服务器...")
    
    try:
        server = NetworkDiagnosticMCPServer()
        import asyncio
        asyncio.run(server.run())
    except KeyboardInterrupt:
        print("\n服务器已停止")
    except Exception as e:
        print(f"服务器启动失败: {e}")
        sys.exit(1)


def show_config():
    """显示当前配置"""
    try:
        config_manager = ConfigManager()
        config_summary = config_manager.get_config_summary()
        
        print("当前配置信息:")
        print(json.dumps(config_summary, ensure_ascii=False, indent=2))
        
    except Exception as e:
        print(f"获取配置失败: {e}")


def generate_sample_config():
    """生成示例配置文件"""
    try:
        config_manager = ConfigManager()
        config_manager.config.save_config()
        print(f"示例配置文件已生成: {config_manager.config.config_file}")
        
    except Exception as e:
        print(f"生成配置文件失败: {e}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="网络互联互通诊断MCP服务启动脚本",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python run_server.py                    # 启动服务器
  python run_server.py --install          # 安装依赖包
  python run_server.py --test             # 测试模块
  python run_server.py --config           # 显示配置
  python run_server.py --generate-config  # 生成示例配置
        """
    )
    
    parser.add_argument(
        "--install", 
        action="store_true", 
        help="安装依赖包"
    )
    
    parser.add_argument(
        "--test", 
        action="store_true", 
        help="测试网络模块"
    )
    
    parser.add_argument(
        "--config", 
        action="store_true", 
        help="显示当前配置"
    )
    
    parser.add_argument(
        "--generate-config", 
        action="store_true", 
        help="生成示例配置文件"
    )
    
    parser.add_argument(
        "--check-deps", 
        action="store_true", 
        help="检查依赖包"
    )
    
    args = parser.parse_args()
    
    # 如果没有指定任何参数，默认启动服务器
    if not any([args.install, args.test, args.config, args.generate_config, args.check_deps]):
        if not check_dependencies():
            if input("依赖包未安装，是否现在安装？(y/n): ").lower() == 'y':
                if install_dependencies():
                    start_server()
                else:
                    sys.exit(1)
            else:
                sys.exit(1)
        else:
            start_server()
        return
    
    # 处理各种命令
    if args.check_deps:
        if check_dependencies():
            print("所有依赖包已安装")
        else:
            print("依赖包缺失")
            sys.exit(1)
    
    if args.install:
        if install_dependencies():
            print("依赖包安装成功")
        else:
            print("依赖包安装失败")
            sys.exit(1)
    
    if args.test:
        if not check_dependencies():
            print("请先安装依赖包")
            sys.exit(1)
        
        if test_network_modules():
            print("所有网络模块测试通过")
        else:
            print("网络模块测试失败")
            sys.exit(1)
    
    if args.config:
        show_config()
    
    if args.generate_config:
        generate_sample_config()


if __name__ == "__main__":
    main()