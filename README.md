# 网络互联互通诊断MCP服务

一个基于MCP协议的网络诊断服务，提供DNS解析、Ping测试、TCP端口测试、路由追踪、MTR网络质量测试、IP归属查询等全面的网络诊断功能。

## 功能特性

### 核心诊断功能
- **DNS解析**: 支持A、AAAA、MX、TXT、NS、CNAME等多种记录类型查询
- **Ping测试**: ICMP协议网络连通性测试，支持丢包率和延迟统计
- **TCP端口测试**: 指定端口的连通性和响应时间测试
- **路由追踪**: 显示数据包到达目标主机的完整路径
- **MTR测试**: 结合Ping和Traceroute的网络质量综合测试
- **IP归属查询**: 精确的IP地址地理位置和网络服务商信息

### 智能分析功能
- **综合网络诊断**: 一键执行多项测试，生成完整的网络诊断报告
- **网络健康检查**: 持续监控网络连接质量，评估网络稳定性
- **批量IP查询**: 支持批量IP地址归属信息查询
- **智能风险评级**: 基于多维度指标的网络质量评估

### 安全与配置
- **灵活配置**: 支持自定义测试参数、阈值和输出格式
- **风险评级**: 基于阈值的网络质量自动评级
- **错误处理**: 完善的异常处理和错误恢复机制
- **性能优化**: 异步处理和多线程优化

## 快速开始

### 环境要求
- Python 3.8+
- 支持Windows、Linux、macOS操作系统
- 需要管理员权限运行某些网络测试

### 安装依赖
```bash
# 安装所有依赖包
pip install -r requirements.txt

# 或者使用启动脚本自动安装
python run_server.py --install
```

### 启动服务
```bash
# 直接启动服务器
python run_server.py

# 检查依赖并启动
python run_server.py --check-deps

# 测试网络模块
python run_server.py --test
```

### 使用示例
启动服务后，可以通过MCP客户端调用以下工具：

```python
# DNS解析
dns_lookup(hostname="baidu.com", record_type="A")

# Ping测试
ping_test(host="8.8.8.8", count=4)

# TCP端口测试
tcping_test(host="baidu.com", port=80, count=4)

# 路由追踪
traceroute(host="google.com", max_hops=30)

# MTR网络质量测试
mtr_test(host="8.8.8.8", count=10)

# IP归属查询
ip_location_query(ip="8.8.8.8")

# 综合网络诊断
comprehensive_diagnostic(host="baidu.com", port=80)

# 批量IP查询
batch_ip_location_query(ips=["8.8.8.8", "114.114.114.114"])

# 网络健康检查
network_health_check(host="baidu.com", duration=60, interval=5)
```

## 项目结构

```
hulianhutong_v1/
├── src/                          # 源代码目录
│   ├── __init__.py              # 包初始化文件
│   ├── network_tools.py         # 网络工具模块
│   ├── ip_location_db.py      # IP归属数据库模块
│   └── main_server.py          # MCP服务器主程序
├── config.py                     # 配置管理模块
├── run_server.py                # 服务启动脚本
├── requirements.txt            # 项目依赖
├── 说明文档.md                  # 项目说明文档
└── README.md                    # 项目文档
```

## 配置说明

### 基本配置
配置文件支持自定义以下参数：

```json
{
  "server": {
    "host": "localhost",
    "port": 8080,
    "debug": false,
    "log_level": "INFO"
  },
  "network_test": {
    "ping_count": 4,
    "ping_timeout": 5,
    "tcping_timeout": 5,
    "traceroute_max_hops": 30
  },
  "ip_location": {
    "database_file": "ip_location_data.json",
    "auto_update": true,
    "update_interval": 86400
  }
}
```

### 阈值配置
支持自定义网络质量评估阈值：

```json
{
  "threshold": {
    "ping_loss_threshold": 5.0,
    "ping_delay_threshold": 200,
    "tcping_success_threshold": 80.0,
    "tcping_delay_threshold": 300
  }
}
```

### 生成配置
使用启动脚本生成示例配置：
```bash
python run_server.py --generate-config
```

## 诊断报告说明

### 网络质量评级
- **优秀(excellent)**: 丢包率<1%，延迟<50ms
- **良好(good)**: 丢包率<5%，延迟<100ms
- **一般(fair)**: 丢包率<15%，延迟<200ms
- **较差(poor)**: 丢包率<30%，延迟<300ms
- **严重(critical)**: 丢包率≥30%，延迟≥300ms

### 诊断指标
- **丢包率**: 网络传输中丢失的数据包百分比
- **延迟**: 数据包往返时间(RTT)
- **抖动**: 延迟的变化程度
- **成功率**: TCP连接成功的百分比
- **路由跳数**: 到达目标主机的网络跳数

## 扩展开发

### 添加新工具
1. 在`network_tools.py`中实现新功能
2. 在`main_server.py`中注册新工具
3. 更新配置和文档

### 自定义IP数据库
1. 准备IP归属数据文件(JSON格式)
2. 更新配置文件中的数据库路径
3. 重启服务加载新数据

### 集成第三方服务
支持集成其他网络诊断API和服务：
- 网络速度测试
- 安全扫描
- 性能监控

## 故障排除

### 常见问题

**Q: 服务启动失败**
A: 检查依赖包是否安装完整，确认端口未被占用

**Q: Ping测试无响应**
A: 确认系统防火墙设置，检查是否需要管理员权限

**Q: IP归属查询不准确**
A: 更新IP归属数据库，或集成更精确的第三方数据源

**Q: 路由追踪超时**
A: 调整traceroute超时参数，检查网络连接

### 调试模式
启动服务时启用调试模式获取详细信息：
```bash
# 修改配置文件启用调试
"debug": true
"log_level": "DEBUG"
```

## 贡献指南

欢迎提交Issue和Pull Request来改进项目：

1. Fork项目仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建Pull Request

### 开发规范
- 遵循PEP 8编码规范
- 添加完整的函数注释
- 包含单元测试
- 更新相关文档

### 性能优化
- 使用异步编程提高并发性能
- 合理设置超时参数
- 实现连接池和缓存机制
- 优化内存使用

## 许可证

本项目采用MIT许可证，详见LICENSE文件。

## 联系方式

如有问题或建议，请通过以下方式联系：
- 提交Issue
- 发送邮件
- 参与讨论

---

**注意**: 本服务需要适当的网络权限，某些功能可能需要管理员权限运行。请确保在合法和授权的网络环境中使用。