# Marzban面板使用完整指南
# Complete Marzban Panel Usage Guide

## 📱 面板访问信息
```yaml
主访问地址: https://panel.just-play.fun:8000
备用地址: https://34.44.45.144:8000
服务器: instance-20250905-151106 (GCP)
容器名: marzban-marzban-1
```

## 🔐 登录问题解决方案

### 方案1: 使用默认/常见凭据尝试
```yaml
尝试凭据组合:
  - admin / admin
  - admin / password  
  - admin / 123456
  - root / admin
  - marzban / marzban
```

### 方案2: CLI重置管理员密码
```bash
# 连接服务器
gcloud compute ssh instance-20250905-151106

# 进入交互式容器 (推荐)
sudo docker exec -it marzban-marzban-1 bash

# 在容器内执行
cd /code
python marzban-cli.py admin create --username admin
# 按提示输入密码

# 或者一行命令创建
python marzban-cli.py admin create --username admin --password newpassword
```

### 方案3: 数据库直接操作
```bash
# 进入容器
sudo docker exec -it marzban-marzban-1 bash

# 使用SQLite查看用户表
sqlite3 /code/db.sqlite3
.tables
.schema users
SELECT username FROM users WHERE is_sudo = 1;

# 重置密码 (需要找到正确的表结构)
UPDATE users SET hashed_password = '[新密码哈希]' WHERE username = 'admin';
```

### 方案4: 重新部署容器
```bash
# 停止并删除现有容器
gcloud compute ssh instance-20250905-151106 --command="sudo docker stop marzban-marzban-1"
gcloud compute ssh instance-20250905-151106 --command="sudo docker rm marzban-marzban-1"

# 重新启动 (保留数据)
gcloud compute ssh instance-20250905-151106 --command="cd /opt/marzban && sudo docker-compose up -d"
```

## 👥 面板用户管理功能

### 创建新用户步骤
1. **登录管理面板** → https://panel.just-play.fun:8000
2. **进入用户管理** → 左侧菜单 "Users"
3. **点击添加用户** → "Add User" 按钮
4. **填写用户信息**:
   ```yaml
   用户名: 自定义用户名
   流量限制: 如 50GB, 100GB
   到期时间: 设置有效期
   协议权限: 选择 VLESS, Trojan 等
   备注: 用户说明信息
   ```
5. **保存用户** → 点击 "Create User"

### 用户配置选项详解
```yaml
基础设置:
  Username: 用户登录名
  Password: 用户密码 (可选)
  Data Limit: 流量限制 (GB)
  Expire Date: 账号到期时间
  
协议设置:
  VLESS: 启用VLESS协议
  Trojan: 启用Trojan协议
  Shadowsocks: 启用SS协议 (如果配置了)
  
高级选项:
  Inbound Tags: 选择可用的入站连接
  Active: 账号激活状态
  Note: 用户备注信息
```

## 🔗 订阅链接生成和使用

### 获取用户订阅链接
1. **进入用户列表** → Users 页面
2. **找到目标用户** → 点击用户行
3. **复制订阅链接** → 点击 "Subscription Link" 图标
4. **选择客户端格式**:
   - **Clash**: 适用于 Clash Verge
   - **V2Ray**: 通用格式，适用于多数客户端
   - **Sing-box**: 新一代客户端格式

### 订阅链接使用方法
```yaml
Clash Verge:
  1. 打开Clash Verge
  2. 点击 "订阅" → "新建订阅"
  3. 粘贴订阅链接
  4. 点击 "保存并更新"

Shadowrocket:
  1. 打开Shadowrocket
  2. 点击右上角 "+"
  3. 选择 "Subscribe"  
  4. 粘贴订阅链接
  5. 点击 "完成"

V2rayN (Windows):
  1. 右键系统托盘图标
  2. 选择 "订阅设置"
  3. 点击 "添加"，粘贴链接
  4. 点击 "确定" 并更新订阅
```

## 🎯 节点配置和命名

### 当前节点配置
```yaml
US-Reality (VLESS+Reality):
  端口: 8443
  类型: 最佳抗检测协议
  适用: 主要使用
  
US-VLESS (VLESS+TLS):
  端口: 2083
  类型: 高兼容性协议
  适用: 备用连接
  
US-Trojan (Trojan+TLS):
  端口: 2087
  类型: 稳定协议
  适用: 兜底方案
```

### 节点命名优化建议
在面板中可以自定义节点显示名称：
```yaml
建议命名规则:
  US-Reality → "🇺🇸 美国-高速"
  US-VLESS → "🇺🇸 美国-标准" 
  US-Trojan → "🇺🇸 美国-备用"
  
命名位置: 
  系统设置 → Inbound配置 → Tag字段
```

## 📊 面板功能模块详解

### 1. 仪表盘 (Dashboard)
- **系统状态**: CPU、内存、网络使用率
- **用户统计**: 在线用户数、总流量
- **实时监控**: 连接数变化图表

### 2. 用户管理 (Users)  
- **用户列表**: 查看所有用户状态
- **用户创建**: 添加新用户账号
- **批量操作**: 批量删除、禁用用户
- **流量统计**: 查看用户使用情况

### 3. 系统设置 (Settings)
- **入站配置**: 修改协议和端口设置
- **核心设置**: Xray核心相关配置  
- **安全设置**: 修改面板密码和权限
- **备份恢复**: 数据备份和恢复功能

### 4. 节点管理 (Hosts/Inbounds)
- **协议配置**: 添加/删除协议支持
- **端口管理**: 修改监听端口
- **证书管理**: SSL证书配置
- **负载均衡**: 多节点负载配置

## 🔧 常见问题解决

### 用户无法连接
```yaml
检查清单:
□ 用户账号是否激活
□ 流量是否已用完  
□ 账号是否已过期
□ 协议配置是否正确
□ 服务器端口是否正常监听

解决方案:
- 重置用户流量限制
- 延长账号有效期
- 检查inbound配置
- 重启Xray服务
```

### 订阅链接无效
```yaml
可能原因:
- 面板域名解析问题
- SSL证书过期
- 订阅格式不兼容

解决方案:  
- 使用IP地址替代域名
- 检查证书状态
- 尝试不同客户端格式
```

### 面板访问缓慢
```yaml
优化建议:
- 清理浏览器缓存
- 检查服务器内存使用
- 重启Marzban容器
- 使用备用访问地址
```

## 📚 进阶用法

### API接口使用
Marzban提供RESTful API，可以程序化管理：
```bash
# 获取API文档
https://panel.just-play.fun:8000/docs

# 常用API端点
GET /api/users        # 获取用户列表
POST /api/users       # 创建用户
PUT /api/users/{id}   # 更新用户
DELETE /api/users/{id} # 删除用户
```

### 批量用户管理
```python
# Python脚本示例
import requests

api_base = "https://panel.just-play.fun:8000/api"
headers = {"Authorization": "Bearer YOUR_TOKEN"}

# 批量创建用户
for i in range(10):
    user_data = {
        "username": f"user{i:03d}",
        "data_limit": 50 * 1024 * 1024 * 1024,  # 50GB
        "expire": "2024-12-31T23:59:59"
    }
    response = requests.post(f"{api_base}/users", json=user_data, headers=headers)
    print(f"Created user{i:03d}: {response.status_code}")
```

---

**更新时间**: 2025-09-08  
**状态**: 待验证登录功能后完善  
**优先级**: 解决登录问题 → 验证用户管理 → 测试订阅功能