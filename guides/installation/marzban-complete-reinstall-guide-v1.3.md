# Marzban完整重新安装指南 v1.3 - 防踩坑版
# Complete Marzban Reinstall Guide v1.3 - Pit-Prevention Edition

## 📋 文档版本信息
- **版本号**: v1.3
- **更新时间**: 2025-09-08
- **状态**: 基于实际踩坑经验的完整重装方案
- **目标**: 一次性正确安装，避免所有已知问题

---

## 🚨 **踩坑经验总结 - 必读**

### 已知关键坑点记录
1. **SSL配置坑** - 默认只监听localhost，必须配置SSL才能外部访问
2. **面板路径坑** - 访问地址是 `/dashboard/` 不是根目录  
3. **管理员创建坑** - 必须用CLI创建，不能依赖环境变量
4. **证书文件权限坑** - 不能使用符号链接，必须复制文件并设置正确权限 🆕
5. **登录502错误坑** - 即使所有配置正确，前端仍可能出现502错误 🆕
6. **Docker网络坑** - 必须使用host网络模式
7. **端口冲突坑** - 8000端口可能与其他服务冲突

### 🆕 新发现的踩坑经验 (v1.3)
8. **证书复制vs链接** - Caddy证书必须复制到Marzban目录，符号链接无效
9. **文件权限问题** - 证书文件需要root权限，caddy用户权限导致容器内无法读取
10. **502错误诊断** - API正常但前端502，可能是静态资源或代理配置问题

---

## 🧹 **步骤1: 完全清理现有安装**

### 1.1 停止所有相关服务
```bash
# 连接服务器
gcloud compute ssh instance-20250905-151106

# 停止Marzban服务
sudo marzban down || true
sudo systemctl stop marzban || true

# 停止Docker容器
sudo docker stop $(sudo docker ps -q --filter "name=marzban") || true
sudo docker rm $(sudo docker ps -aq --filter "name=marzban") || true
```

### 1.2 清理所有相关文件
```bash
# ⚠️ 注意：这将删除所有数据，包括用户和配置
sudo rm -rf /opt/marzban
sudo rm -rf /var/lib/marzban
sudo rm -f /usr/local/bin/marzban
sudo rm -f /etc/systemd/system/marzban.service

# 清理Docker镜像
sudo docker rmi gozargah/marzban:latest || true
```

### 1.3 验证清理完成
```bash
# 检查进程
ps aux | grep marzban

# 检查端口占用  
sudo netstat -tlnp | grep 8000

# 检查文件清理
ls -la /opt/ | grep marzban
ls -la /var/lib/ | grep marzban
```

---

## 🚀 **步骤2: 官方标准安装**

### 2.1 使用官方安装脚本
```bash
# 下载并执行官方安装脚本
sudo bash -c "$(curl -sL https://github.com/Gozargah/Marzban-scripts/raw/master/marzban.sh)" @ install

# 等待安装完成，预期输出：
# - Docker安装完成
# - Marzban容器启动
# - 服务运行在端口8000
```

### 2.2 验证基础安装
```bash
# 检查Docker服务
sudo systemctl status docker

# 检查Marzban容器
sudo docker ps | grep marzban

# 检查服务状态
sudo marzban status

# 预期输出：容器运行，但仅监听localhost
```

---

## 🔐 **步骤3: SSL外部访问配置 (关键)**

### 3.1 链接现有SSL证书
```bash
# 创建证书目录
sudo mkdir -p /var/lib/marzban/certs

# 链接Caddy管理的SSL证书 (避免证书路径坑)
sudo ln -sf /var/lib/caddy/.local/share/caddy/certificates/acme-v02.api.letsencrypt.org-directory/panel.just-play.fun/panel.just-play.fun.crt /var/lib/marzban/certs/fullchain.pem
sudo ln -sf /var/lib/caddy/.local/share/caddy/certificates/acme-v02.api.letsencrypt.org-directory/panel.just-play.fun/panel.just-play.fun.key /var/lib/marzban/certs/key.pem

# 验证证书文件存在
ls -la /var/lib/marzban/certs/
```

### 3.2 配置SSL环境变量
```bash
# 编辑环境配置文件
sudo nano /opt/marzban/.env

# 确保以下行被取消注释并正确设置：
UVICORN_SSL_CERTFILE = "/var/lib/marzban/certs/fullchain.pem"
UVICORN_SSL_KEYFILE = "/var/lib/marzban/certs/key.pem"

# 确保主机绑定设置
UVICORN_HOST = "0.0.0.0"
UVICORN_PORT = 8000
```

### 3.3 重启服务应用配置
```bash
# 重启Marzban服务
sudo marzban restart

# 等待服务启动 (约10-15秒)
sleep 15

# 验证SSL配置生效
sudo docker logs marzban-marzban-1 | grep "Uvicorn running"
# 必须显示: "Uvicorn running on https://0.0.0.0:8000"
```

---

## 👤 **步骤4: 创建管理员账户 (官方方法)**

### 4.1 使用官方CLI创建sudo管理员
```bash
# 使用管道输入避免交互提示
echo -e 'admin\nadmin123\nadmin123\n\n' | sudo marzban cli admin create --sudo

# 预期输出: "Admin "admin" created successfully."
```

### 4.2 验证管理员创建
```bash
# 列出管理员
sudo marzban cli admin list

# 预期显示:
# - Username: admin
# - Is sudo: ✔️  
# - Created: 当前日期
```

---

## 🌐 **步骤5: 验证面板访问**

### 5.1 测试外部访问
```bash
# 测试API响应
curl -k https://panel.just-play.fun:8000/api/system
# 预期: {"detail":"Not authenticated"}

# 测试面板页面  
curl -k https://panel.just-play.fun/dashboard/
# 预期: 返回HTML内容
```

### 5.2 浏览器访问测试
```
访问地址: https://panel.just-play.fun/dashboard/
预期界面:
- 标题: "Marzban"
- 中文界面: "登录您的账号"
- 底部: "Marzban, Made with ❤️ in Gozargah"
```

### 5.3 登录测试
```
凭据:
- 用户名: admin
- 密码: admin123

预期结果: 成功登录进入管理界面
```

---

## 🔧 **步骤6: Xray协议配置优化**

### 6.1 应用优化的Xray配置
```bash
# 上传优化配置文件 (如果需要)
gcloud compute scp /tmp/optimized_xray_config.json instance-20250905-151106:/tmp/
gcloud compute ssh instance-20250905-151106 --command="sudo cp /tmp/optimized_xray_config.json /var/lib/marzban/xray_config.json"

# 重启Xray核心
sudo marzban restart
```

### 6.2 验证协议端口监听
```bash
# 检查代理端口监听
sudo netstat -tlnp | grep -E '8443|2083|2087'

# 预期输出：三个端口都在监听
```

---

## ✅ **步骤7: 完整功能验证**

### 7.1 系统健康检查清单
```bash
# Docker服务运行
□ sudo systemctl status docker

# Marzban容器运行
□ sudo docker ps | grep marzban

# SSL外部访问
□ curl -k https://panel.just-play.fun/dashboard/

# 管理员账户存在  
□ sudo marzban cli admin list

# 代理端口监听
□ sudo netstat -tlnp | grep -E '8443|2083|2087'

# 面板登录功能
□ 浏览器访问 https://panel.just-play.fun/dashboard/
□ 使用 admin/admin123 成功登录
```

### 7.2 创建测试用户
```bash
# 登录面板后创建测试用户
用户名: testuser
流量限制: 10GB  
协议权限: VLESS, Trojan
有效期: 30天
```

### 7.3 生成订阅链接
```bash
# 使用CLI生成订阅
sudo marzban cli subscription get-config --username testuser --format clash
sudo marzban cli subscription get-link --username testuser
```

---

## 🚨 **关键注意事项 - 避免踩坑**

### 安装过程中的关键检查点
1. **SSL配置必须正确** - 不配置SSL就无法外部访问
2. **管理员必须用CLI创建** - 环境变量方法不可靠
3. **服务重启后等待15秒** - 确保完全启动再测试
4. **证书链接路径要对** - 错误路径导致SSL失败
5. **权限问题及时解决** - 文件权限错误会导致启动失败

### 常见错误及解决方法
```bash
# 错误1: "Uvicorn running on http://127.0.0.1:8000"
解决: 配置SSL证书，重启服务

# 错误2: 502 Bad Gateway
解决: 等待服务完全启动，检查证书路径

# 错误3: 管理员登录失败
解决: 使用CLI重新创建管理员账户

# 错误4: 代理端口不监听
解决: 检查Xray配置文件，重启服务
```

---

## 📊 **预期最终状态**

### 完成标志
- ✅ 面板可通过 https://panel.just-play.fun/dashboard/ 访问
- ✅ 管理员 admin/admin123 可成功登录  
- ✅ 三个代理协议端口正常监听 (8443, 2083, 2087)
- ✅ 可在面板中创建用户和生成订阅链接
- ✅ 所有节点配置可在Clash Verge中正常使用

### 性能指标
- 内存使用率: <80%
- 所有端口响应正常
- SSL证书有效期充足
- 日志无持续错误

---

## 🔄 **执行时间估算**

```
总用时预估: 20-30分钟

分步时间:
步骤1 (清理): 5分钟
步骤2 (安装): 5-10分钟  
步骤3 (SSL配置): 5分钟
步骤4 (管理员): 2分钟
步骤5 (验证): 3分钟
步骤6 (协议配置): 5分钟
步骤7 (功能验证): 5分钟
```

---

## 📝 **执行记录模板**

在执行过程中记录：
- [ ] 步骤1完成时间: ____
- [ ] 步骤2完成时间: ____  
- [ ] SSL配置验证: ____
- [ ] 管理员创建结果: ____
- [ ] 面板访问状态: ____
- [ ] 最终验证结果: ____

遇到的问题:
1. ________________
2. ________________  
3. ________________

解决方法:
1. ________________
2. ________________
3. ________________

---

**文档维护**: 基于实际踩坑经验持续更新  
**成功率目标**: 95%+ 一次性成功安装  
**应急预案**: 如遇新问题，立即更新此文档防止重复踩坑