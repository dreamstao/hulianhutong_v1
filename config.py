"""
配置管理模块
提供统一的配置管理功能
"""

import json
import os
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict


@dataclass
class ServerConfig:
    """服务器配置"""
    host: str = "localhost"
    port: int = 8080
    debug: bool = False
    log_level: str = "INFO"
    max_connections: int = 100


@dataclass
class NetworkTestConfig:
    """网络测试配置"""
    ping_count: int = 4
    ping_timeout: int = 5
    tcping_timeout: int = 5
    traceroute_max_hops: int = 30
    traceroute_timeout: int = 120
    mtr_count: int = 10
    dns_timeout: int = 5


@dataclass
class IPLocationConfig:
    """IP归属数据库配置"""
    database_file: str = "ip_location_data.json"
    auto_update: bool = True
    update_interval: int = 86400  # 24小时
    cache_size: int = 10000


@dataclass
class ThresholdConfig:
    """阈值配置"""
    ping_loss_threshold: float = 5.0  # 丢包率阈值(%)
    ping_delay_threshold: int = 200  # 延迟阈值(ms)
    tcping_success_threshold: float = 80.0  # TCP成功率阈值(%)
    tcping_delay_threshold: int = 300  # TCP延迟阈值(ms)
    dns_response_threshold: int = 1000  # DNS响应时间阈值(ms)


@dataclass
class RiskRatingConfig:
    """风险评级配置"""
    excellent_threshold: float = 1.0  # 优秀阈值
    good_threshold: float = 5.0  # 良好阈值
    fair_threshold: float = 15.0  # 一般阈值
    poor_threshold: float = 30.0  # 较差阈值


@dataclass
class SecurityConfig:
    """安全配置"""
    max_requests_per_minute: int = 100
    enable_rate_limiting: bool = True
    allowed_ips: list = None
    blocked_ips: list = None
    
    def __post_init__(self):
        if self.allowed_ips is None:
            self.allowed_ips = []
        if self.blocked_ips is None:
            self.blocked_ips = []


@dataclass
class OutputConfig:
    """输出配置"""
    format: str = "json"  # json, text, html
    include_timestamp: bool = True
    include_location_info: bool = True
    detailed_output: bool = True
    max_output_length: int = 10000


@dataclass
class KnowledgeBaseConfig:
    """知识库配置"""
    enable_knowledge_base: bool = True
    knowledge_base_file: str = "network_knowledge.json"
    auto_suggest: bool = True
    similarity_threshold: float = 0.7


class Config:
    """配置类"""
    
    def __init__(self, config_file: str = None):
        self.config_file = config_file or "config.json"
        
        # 初始化各个配置模块
        self.server = ServerConfig()
        self.network_test = NetworkTestConfig()
        self.ip_location = IPLocationConfig()
        self.threshold = ThresholdConfig()
        self.risk_rating = RiskRatingConfig()
        self.security = SecurityConfig()
        self.output = OutputConfig()
        self.knowledge_base = KnowledgeBaseConfig()
        
        # 加载配置
        self.load_config()
    
    def load_config(self) -> bool:
        """
        加载配置文件
        
        Returns:
            加载成功返回True，失败返回False
        """
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                
                # 更新各个配置模块
                if 'server' in config_data:
                    self._update_config(self.server, config_data['server'])
                if 'network_test' in config_data:
                    self._update_config(self.network_test, config_data['network_test'])
                if 'ip_location' in config_data:
                    self._update_config(self.ip_location, config_data['ip_location'])
                if 'threshold' in config_data:
                    self._update_config(self.threshold, config_data['threshold'])
                if 'risk_rating' in config_data:
                    self._update_config(self.risk_rating, config_data['risk_rating'])
                if 'security' in config_data:
                    self._update_config(self.security, config_data['security'])
                if 'output' in config_data:
                    self._update_config(self.output, config_data['output'])
                if 'knowledge_base' in config_data:
                    self._update_config(self.knowledge_base, config_data['knowledge_base'])
                
                return True
            else:
                # 如果配置文件不存在，创建默认配置
                self.save_config()
                return True
                
        except Exception as e:
            print(f"加载配置文件失败: {e}")
            return False
    
    def save_config(self) -> bool:
        """
        保存配置文件
        
        Returns:
            保存成功返回True，失败返回False
        """
        try:
            config_data = {
                'server': asdict(self.server),
                'network_test': asdict(self.network_test),
                'ip_location': asdict(self.ip_location),
                'threshold': asdict(self.threshold),
                'risk_rating': asdict(self.risk_rating),
                'security': asdict(self.security),
                'output': asdict(self.output),
                'knowledge_base': asdict(self.knowledge_base)
            }
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)
            
            return True
            
        except Exception as e:
            print(f"保存配置文件失败: {e}")
            return False
    
    def _update_config(self, config_obj, config_data: Dict):
        """更新配置对象"""
        for key, value in config_data.items():
            if hasattr(config_obj, key):
                setattr(config_obj, key, value)
    
    def get_all_config(self) -> Dict[str, Any]:
        """获取所有配置"""
        return {
            'server': asdict(self.server),
            'network_test': asdict(self.network_test),
            'ip_location': asdict(self.ip_location),
            'threshold': asdict(self.threshold),
            'risk_rating': asdict(self.risk_rating),
            'security': asdict(self.security),
            'output': asdict(self.output),
            'knowledge_base': asdict(self.knowledge_base)
        }
    
    def update_config(self, section: str, config_data: Dict) -> bool:
        """
        更新指定配置部分
        
        Args:
            section: 配置部分名称
            config_data: 配置数据
            
        Returns:
            更新成功返回True，失败返回False
        """
        try:
            if hasattr(self, section):
                config_obj = getattr(self, section)
                self._update_config(config_obj, config_data)
                return self.save_config()
            return False
        except Exception as e:
            print(f"更新配置失败: {e}")
            return False


class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_file: str = None):
        self.config = Config(config_file)
    
    def get_network_test_config(self) -> NetworkTestConfig:
        """获取网络测试配置"""
        return self.config.network_test
    
    def get_server_config(self) -> ServerConfig:
        """获取服务器配置"""
        return self.config.server
    
    def get_ip_location_config(self) -> IPLocationConfig:
        """获取IP归属配置"""
        return self.config.ip_location
    
    def get_threshold_config(self) -> ThresholdConfig:
        """获取阈值配置"""
        return self.config.threshold
    
    def get_risk_rating_config(self) -> RiskRatingConfig:
        """获取风险评级配置"""
        return self.config.risk_rating
    
    def get_security_config(self) -> SecurityConfig:
        """获取安全配置"""
        return self.config.security
    
    def get_output_config(self) -> OutputConfig:
        """获取输出配置"""
        return self.config.output
    
    def get_knowledge_base_config(self) -> KnowledgeBaseConfig:
        """获取知识库配置"""
        return self.config.knowledge_base
    
    def validate_threshold(self, metric: str, value: float) -> str:
        """
        验证阈值并返回评级
        
        Args:
            metric: 指标名称 (ping_loss, ping_delay, tcping_success, tcping_delay, dns_response)
            value: 指标值
            
        Returns:
            评级结果 (excellent, good, fair, poor, critical)
        """
        threshold = self.config.threshold
        risk_rating = self.config.risk_rating
        
        if metric == "ping_loss":
            if value <= risk_rating.excellent_threshold:
                return "excellent"
            elif value <= risk_rating.good_threshold:
                return "good"
            elif value <= risk_rating.fair_threshold:
                return "fair"
            elif value <= risk_rating.poor_threshold:
                return "poor"
            else:
                return "critical"
        
        elif metric == "ping_delay":
            if value <= 50:
                return "excellent"
            elif value <= 100:
                return "good"
            elif value <= 200:
                return "fair"
            elif value <= 300:
                return "poor"
            else:
                return "critical"
        
        elif metric == "tcping_success":
            if value >= 95:
                return "excellent"
            elif value >= 90:
                return "good"
            elif value >= 80:
                return "fair"
            elif value >= 60:
                return "poor"
            else:
                return "critical"
        
        elif metric == "tcping_delay":
            if value <= 100:
                return "excellent"
            elif value <= 200:
                return "good"
            elif value <= 300:
                return "fair"
            elif value <= 500:
                return "poor"
            else:
                return "critical"
        
        elif metric == "dns_response":
            if value <= 100:
                return "excellent"
            elif value <= 300:
                return "good"
            elif value <= 1000:
                return "fair"
            elif value <= 2000:
                return "poor"
            else:
                return "critical"
        
        return "unknown"
    
    def get_config_summary(self) -> Dict[str, Any]:
        """获取配置摘要"""
        return {
            "server": {
                "host": self.config.server.host,
                "port": self.config.server.port,
                "debug": self.config.server.debug
            },
            "network_test": {
                "ping_count": self.config.network_test.ping_count,
                "ping_timeout": self.config.network_test.ping_timeout,
                "traceroute_max_hops": self.config.network_test.traceroute_max_hops
            },
            "ip_location": {
                "database_file": self.config.ip_location.database_file,
                "auto_update": self.config.ip_location.auto_update
            },
            "threshold": {
                "ping_loss_threshold": self.config.threshold.ping_loss_threshold,
                "ping_delay_threshold": self.config.threshold.ping_delay_threshold,
                "tcping_success_threshold": self.config.threshold.tcping_success_threshold
            }
        }


# 测试代码
if __name__ == "__main__":
    # 创建配置管理器
    config_manager = ConfigManager("test_config.json")
    
    # 获取各个配置模块
    print("=== 配置信息 ===")
    server_config = config_manager.get_server_config()
    print(f"服务器配置: host={server_config.host}, port={server_config.port}")
    
    network_config = config_manager.get_network_test_config()
    print(f"网络测试配置: ping_count={network_config.ping_count}, timeout={network_config.ping_timeout}")
    
    ip_config = config_manager.get_ip_location_config()
    print(f"IP归属配置: database_file={ip_config.database_file}")
    
    # 测试阈值验证
    print("\n=== 阈值验证测试 ===")
    test_values = [
        ("ping_loss", 2.5),
        ("ping_delay", 150),
        ("tcping_success", 85),
        ("dns_response", 500)
    ]
    
    for metric, value in test_values:
        rating = config_manager.validate_threshold(metric, value)
        print(f"{metric} = {value}: 评级为 {rating}")
    
    # 获取配置摘要
    print("\n=== 配置摘要 ===")
    summary = config_manager.get_config_summary()
    print(json.dumps(summary, ensure_ascii=False, indent=2))