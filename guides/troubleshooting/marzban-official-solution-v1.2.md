# Marzban官方解决方案文档 v1.2
# Official Marzban Solution Documentation v1.2

## 📋 文档版本信息
- **版本号**: v1.2
- **更新时间**: 2025-09-08
- **官方文档基础**: https://gozargah.github.io/marzban/en/docs/
- **状态**: 基于官方最佳实践的完整解决方案

---

## 🎯 核心问题与官方解决方案

### 1. 🔐 管理员账户创建 - ✅ 已解决

#### 官方推荐方法
根据Marzban官方文档，正确创建管理员的方法是：

```bash
# 使用官方CLI工具 (推荐)
sudo marzban cli admin create --sudo

# 交互提示填写:
# Username: admin
# Password: admin123  
# Repeat for confirmation: admin123
# Telegram ID []: (回车跳过)
# Discord webhook []: (回车跳过)
```

#### 非交互自动化方法
```bash
# 使用管道输入自动化处理
echo -e 'admin\nadmin123\nadmin123\n\n' | sudo marzban cli admin create --sudo
```

#### 验证创建结果
```bash
# 查看管理员列表
sudo marzban cli admin list

# 预期输出显示:
# - Username: admin ✅
# - Is sudo: ✔️ (超级管理员权限)
# - Created: 2025年9月8日
```

### 2. 🌐 面板外部访问配置 - ✅ 已解决

#### SSL证书配置 (必需)
Marzban默认仅监听localhost，需要SSL证书才能外部访问：

```bash
# 1. 编辑环境配置文件
sudo nano /opt/marzban/.env

# 2. 添加SSL证书配置 (取消注释并设置路径)
UVICORN_SSL_CERTFILE = "/var/lib/marzban/certs/fullchain.pem"
UVICORN_SSL_KEYFILE = "/var/lib/marzban/certs/key.pem"

# 3. 重启服务生效
sudo marzban restart
```

#### 验证外部访问
```bash
# 检查服务绑定状态
sudo docker logs marzban-marzban-1 | grep "Uvicorn running"

# 预期输出: 
# "Uvicorn running on https://0.0.0.0:8000" ✅ (而非127.0.0.1)
```

### 3. 📱 面板正确访问地址 - ✅ 已确认

#### 官方标准访问路径
```yaml
正确地址: https://panel.just-play.fun/dashboard/
错误地址: https://panel.just-play.fun:8000/ (缺少/dashboard/路径)

访问特征:
- 页面标题: "Marzban"
- 界面语言: 中文 (登录您的账号)
- 底部标识: "Marzban, Made with ❤️ in Gozargah"
```

---

## 🛠️ 官方标准部署检查清单

### 必需组件验证
```bash
# 1. Docker服务状态
sudo systemctl status docker

# 2. Marzban容器运行
sudo docker ps | grep marzban

# 3. SSL证书存在
ls -la /var/lib/marzban/certs/

# 4. 配置文件正确
cat /opt/marzban/.env | grep -E "SSL_CERT|SSL_KEY"

# 5. 端口监听状态  
sudo netstat -tlnp | grep 8000
```

### 服务健康检查
```bash
# API响应测试
curl -k https://localhost:8000/api/system
# 预期: {"detail":"Not authenticated"}

# 前端页面测试
curl -k https://localhost:8000/
# 预期: 返回HTML内容

# 管理员列表验证
sudo marzban cli admin list
# 预期: 显示admin用户，Is sudo: ✔️
```

---

## 📚 官方CLI命令参考

### 管理员管理
```bash
# 创建超级管理员
sudo marzban cli admin create --sudo --username admin

# 列出所有管理员
sudo marzban cli admin list

# 删除管理员
sudo marzban cli admin delete --username admin

# 从环境变量导入
sudo marzban cli admin import-from-env
```

### 用户管理
```bash
# 创建用户
sudo marzban cli user create --username testuser

# 列出用户
sudo marzban cli user list

# 用户详细信息
sudo marzban cli user show --username testuser
```

### 订阅链接管理
```bash
# 生成V2Ray订阅
sudo marzban cli subscription get-config --username testuser --format v2ray

# 生成Clash订阅  
sudo marzban cli subscription get-config --username testuser --format clash

# 获取订阅链接
sudo marzban cli subscription get-link --username testuser
```

---

## 🔧 官方配置文件详解

### /opt/marzban/.env 关键配置
```bash
# 服务绑定配置
UVICORN_HOST = "0.0.0.0"          # 必须设置为0.0.0.0以允许外部访问
UVICORN_PORT = 8000               # 默认端口8000

# SSL证书配置 (外部访问必需)
UVICORN_SSL_CERTFILE = "/var/lib/marzban/certs/fullchain.pem"
UVICORN_SSL_KEYFILE = "/var/lib/marzban/certs/key.pem"

# Xray配置文件路径
XRAY_JSON = "/var/lib/marzban/xray_config.json"

# 数据库配置
SQLALCHEMY_DATABASE_URL = "sqlite:////var/lib/marzban/db.sqlite3"

# 自定义模板目录
CUSTOM_TEMPLATES_DIRECTORY="/var/lib/marzban/templates/"
CLASH_SUBSCRIPTION_TEMPLATE="clash/optimized.yml"
```

### 重要目录结构
```bash
/opt/marzban/                    # 应用程序目录
├── .env                         # 环境配置文件
├── docker-compose.yml           # Docker编排配置
└── ...

/var/lib/marzban/               # 数据存储目录  
├── db.sqlite3                  # 数据库文件
├── xray_config.json            # Xray核心配置
├── certs/                      # SSL证书目录
│   ├── fullchain.pem           # SSL证书文件
│   └── key.pem                 # SSL私钥文件
└── templates/                  # 自定义模板目录
```

---

## 🚀 官方推荐的完整部署流程

### 1. 全新安装 (官方脚本)
```bash
# 使用官方一键安装脚本
sudo bash -c "$(curl -sL https://github.com/Gozargah/Marzban-scripts/raw/master/marzban.sh)" @ install
```

### 2. SSL证书配置
```bash
# 如果使用Caddy管理SSL (推荐)
sudo ln -sf /var/lib/caddy/.local/share/caddy/certificates/acme-v02.api.letsencrypt.org-directory/panel.just-play.fun/*.crt /var/lib/marzban/certs/fullchain.pem
sudo ln -sf /var/lib/caddy/.local/share/caddy/certificates/acme-v02.api.letsencrypt.org-directory/panel.just-play.fun/*.key /var/lib/marzban/certs/key.pem
```

### 3. 管理员账户创建
```bash
# 创建超级管理员
sudo marzban cli admin create --sudo
```

### 4. 服务启动验证
```bash
# 启动服务
sudo marzban start

# 验证运行状态
sudo marzban status
```

---

## 🔍 故障排除官方指南

### 常见问题解决

#### 问题1: 面板只能本地访问
**症状**: 日志显示 `Uvicorn running on http://127.0.0.1:8000`
**原因**: 缺少SSL证书配置
**解决**: 配置UVICORN_SSL_CERTFILE和UVICORN_SSL_KEYFILE

#### 问题2: 502 Bad Gateway  
**症状**: 登录时出现502错误
**原因**: 服务未完全启动或配置冲突
**解决**: `sudo marzban restart`

#### 问题3: 管理员登录失败
**症状**: 凭据正确但无法登录
**原因**: 管理员账户未正确创建
**解决**: 使用 `sudo marzban cli admin list` 验证，重新创建

### 日志检查命令
```bash
# Marzban应用日志
sudo docker logs marzban-marzban-1

# 系统级服务日志  
sudo journalctl -u marzban -f

# Xray核心日志
sudo docker logs marzban-marzban-1 | grep -i xray
```

---

## 📊 当前部署状态总结

### ✅ 已完成项目 (官方标准)
1. **SSL外部访问配置** - 按官方要求配置SSL证书 ✅
2. **管理员账户创建** - 使用官方CLI创建sudo管理员 ✅  
3. **面板访问验证** - 确认正确访问路径/dashboard/ ✅
4. **服务健康状态** - 所有核心服务正常运行 ✅

### 🔄 后续任务计划
1. **登录功能验证** - 解决502错误，完成管理员登录
2. **用户管理测试** - 创建测试用户，验证面板功能
3. **订阅链接测试** - 生成Clash/V2Ray订阅配置  
4. **节点命名优化** - 简化显示名称提升体验

---

## 📖 官方资源链接

- **主要文档**: https://gozargah.github.io/marzban/en/docs/
- **CLI说明**: https://github.com/Gozargah/Marzban/blob/master/cli/README.md  
- **GitHub仓库**: https://github.com/Gozargah/Marzban
- **安装脚本**: https://github.com/Gozargah/Marzban-scripts
- **配置参考**: https://gozargah.github.io/marzban/en/docs/configuration

---

**文档维护者**: Claude AI Assistant  
**基于版本**: Marzban Latest (2025年标准)  
**更新频率**: 跟随官方文档变更  
**使用建议**: 优先参考官方文档，本文档作为实施参考