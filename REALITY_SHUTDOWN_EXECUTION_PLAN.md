# Reality协议停用 + 替代方案部署执行计划
# Reality Protocol Shutdown + Alternative Solutions Deployment Plan

**创建时间**: 2025-09-09 12:00  
**执行状态**: 🟡 准备执行  
**预计时间**: 2.5小时  

---

## 🎯 **执行目标**

### 主要目标
- **停用Reality协议** (8443端口) - 避免GFW识别风险
- **部署5种替代协议** - 提供更安全的连接选项  
- **实现7/7协议正常** - 从当前3/4提升到完整协议矩阵
- **完整文档记录** - 创建详细操作手册和Git记录

### 预期收益
```yaml
协议数量: 3个可用 → 7个可用 (133%提升)
安全性: 移除识别风险 + 增强伪装能力
性能: 新增QUIC高性能选项  
文档: 完整的操作和维护体系
```

---

## 🖥️ **服务器连接方法**

### 连接信息
```bash
# 服务器基本信息
服务器名称: instance-20250905-151106
云平台: Google Cloud Platform (GCP)
系统: Ubuntu + Docker
容器: marzban-marzban-1
面板地址: https://panel.just-play.fun/dashboard/
管理员: admin/admin123
```

### 1. SSH连接服务器
```bash
# 方法1: 使用gcloud命令 (推荐)
gcloud compute ssh instance-20250905-151106

# 方法2: 直接SSH连接 (如果配置了密钥)
ssh user@34.44.45.144

# 连接成功后验证环境
docker ps | grep marzban
docker exec -it marzban-marzban-1 bash
```

### 2. 验证当前系统状态
```bash
# 检查Marzban容器状态
docker ps -a | grep marzban

# 检查当前协议配置
docker exec -it marzban-marzban-1 cat /var/lib/xray/config.json | jq '.inbounds[] | {port, protocol, tag}'

# 检查系统资源
docker stats --no-stream marzban-marzban-1
```

---

## 📋 **详细执行Todo List**

### 阶段一：Reality协议安全停用 ⏱️ 15分钟

#### ☐ 1. 备份当前Xray配置文件
```bash
# 创建带时间戳的备份
docker exec -it marzban-marzban-1 cp /var/lib/xray/config.json /var/lib/xray/config.json.$(date +%Y%m%d_%H%M%S).backup

# 验证备份文件
docker exec -it marzban-marzban-1 ls -la /var/lib/xray/config.json*

# 验证JSON格式正确性
docker exec -it marzban-marzban-1 jq empty /var/lib/xray/config.json && echo "✅ JSON格式正确"
```

#### ☐ 2. 关闭Reality协议(8443端口)
```bash
# 方法1: 通过Marzban面板操作
# 1. 访问 https://panel.just-play.fun/dashboard/
# 2. 登录 admin/admin123
# 3. 进入 Core Settings
# 4. 找到8443端口的Reality入站配置
# 5. 删除或禁用该配置段

# 方法2: 直接修改配置文件 (备用方案)
# 移除8443端口的Reality入站配置
```

#### ☐ 3. 清理用户Reality协议配置
```bash
# 通过面板操作：
# 1. 进入用户管理页面
# 2. 编辑testuser和realitytest用户
# 3. 取消勾选US-Reality协议选项
# 4. 保存用户配置
```

#### ☐ 4. 验证系统稳定性
```bash
# 重启Marzban服务
docker restart marzban-marzban-1

# 等待服务启动 (约30秒)
sleep 30

# 验证其他协议正常工作
docker exec -it marzban-marzban-1 netstat -tlnp | grep -E ":(2083|2087|1080) "

# 检查面板访问正常
curl -I https://panel.just-play.fun/dashboard/
```

### 阶段二：协议矩阵扩展 ⏱️ 60分钟

#### ☐ 5. 部署Trojan+WebSocket(2088端口)
```bash
# 配置内容 (通过面板Core Settings添加)：
```
```json
{
  "port": 2088,
  "protocol": "trojan",
  "settings": {
    "clients": []
  },
  "streamSettings": {
    "network": "ws",
    "security": "tls",
    "tlsSettings": {
      "serverName": "www.cloudflare.com",
      "certificates": [{
        "certificateFile": "/var/lib/marzban/certs/fullchain.pem",
        "keyFile": "/var/lib/marzban/certs/privkey.pem"
      }],
      "alpn": ["http/1.1"]
    },
    "wsSettings": {
      "path": "/trojan-ws-path",
      "headers": {
        "Host": "www.cloudflare.com",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
      }
    }
  },
  "tag": "US-Trojan-WS"
}
```

#### ☐ 6. 部署Trojan+gRPC(2089端口)
```bash
# 配置内容：
```
```json
{
  "port": 2089,
  "protocol": "trojan",
  "settings": {
    "clients": []
  },
  "streamSettings": {
    "network": "grpc",
    "security": "tls",
    "tlsSettings": {
      "serverName": "www.google.com",
      "certificates": [{
        "certificateFile": "/var/lib/marzban/certs/fullchain.pem",
        "keyFile": "/var/lib/marzban/certs/privkey.pem"
      }],
      "alpn": ["h2", "http/1.1"]
    },
    "grpcSettings": {
      "serviceName": "TrojanGrpcService",
      "multiMode": true,
      "idle_timeout": 60,
      "health_check_timeout": 20
    }
  },
  "tag": "US-Trojan-gRPC"
}
```

#### ☐ 7. 部署VLESS+WebSocket(2084端口)
```bash
# 配置内容：
```
```json
{
  "port": 2084,
  "protocol": "vless",
  "settings": {
    "clients": [],
    "decryption": "none"
  },
  "streamSettings": {
    "network": "ws",
    "security": "tls",
    "tlsSettings": {
      "serverName": "www.microsoft.com",
      "certificates": [{
        "certificateFile": "/var/lib/marzban/certs/fullchain.pem",
        "keyFile": "/var/lib/marzban/certs/privkey.pem"
      }]
    },
    "wsSettings": {
      "path": "/vless-ws-path",
      "headers": {
        "Host": "www.microsoft.com"
      }
    }
  },
  "tag": "US-VLESS-WS"
}
```

#### ☐ 8. 部署Shadowsocks2022(1081端口)
```bash
# 先生成SS2022密码
docker exec -it marzban-marzban-1 openssl rand -base64 32

# 配置内容：
```
```json
{
  "port": 1081,
  "protocol": "shadowsocks",
  "settings": {
    "method": "2022-blake3-aes-256-gcm",
    "password": "GENERATED_BASE64_PASSWORD",
    "clients": [],
    "network": "tcp,udp"
  },
  "streamSettings": {
    "sockopt": {
      "tcpFastOpen": true,
      "tcpNoDelay": true
    }
  },
  "tag": "US-SS2022"
}
```

### 阶段三：Hysteria2独立部署 ⏱️ 45分钟

#### ☐ 9. 独立部署Hysteria2(8080端口)
```bash
# 创建hysteria2用户
sudo useradd -r -s /bin/false hysteria2

# 下载Hysteria2二进制文件
sudo wget https://download.hysteria.network/app/latest/hysteria-linux-amd64 -O /usr/local/bin/hysteria2
sudo chmod +x /usr/local/bin/hysteria2

# 创建配置目录
sudo mkdir -p /etc/hysteria2
sudo chown hysteria2:hysteria2 /etc/hysteria2

# 创建配置文件
sudo cat > /etc/hysteria2/config.yaml << 'EOF'
listen: :8080

tls:
  cert: /var/lib/marzban/certs/fullchain.pem
  key: /var/lib/marzban/certs/privkey.pem

auth:
  type: password
  password: "HysteriaSecure2025"

masquerade:
  type: proxy
  proxy:
    url: https://www.google.com
    rewriteHost: true

quic:
  initStreamReceiveWindow: 26843545
  maxStreamReceiveWindow: 26843545
  initConnReceiveWindow: 67108864
  maxConnReceiveWindow: 67108864
  maxIdleTimeout: 30s

obfs:
  type: salamander
  salamander:
    password: "ObfsKey2025"

bandwidth:
  up: 1 gbps
  down: 1 gbps
EOF

# 创建systemd服务
sudo cat > /etc/systemd/system/hysteria2.service << 'EOF'
[Unit]
Description=Hysteria2 Proxy Server
After=network.target

[Service]
Type=simple
ExecStart=/usr/local/bin/hysteria2 server -c /etc/hysteria2/config.yaml
Restart=always
RestartSec=5
User=hysteria2
Group=hysteria2

[Install]
WantedBy=multi-user.target
EOF

# 启动服务
sudo systemctl daemon-reload
sudo systemctl enable hysteria2
sudo systemctl start hysteria2

# 验证服务状态
sudo systemctl status hysteria2
```

### 阶段四：文档记录和验证 ⏱️ 30分钟

#### ☐ 10. 创建详细执行文档
```bash
# 将在本地创建以下文档：
# - REALITY_SHUTDOWN_EXECUTION_PLAN.md (本文件)
# - PROTOCOL_CONFIGURATION_GUIDE.md
# - TESTING_VERIFICATION_PROCEDURES.md
# - ROLLBACK_EMERGENCY_PLAN.md
# - HYSTERIA2_CLIENT_CONFIGURATION.md
```

#### ☐ 11. 测试验证所有协议
```bash
# 端口连通性测试
for port in 2083 2087 1080 2088 2089 2084 1081 8080; do
    echo "Testing port $port..."
    timeout 5 bash -c "echo >/dev/tcp/localhost/$port" 2>/dev/null && echo "✅ Port $port is open" || echo "❌ Port $port is closed"
done

# 通过面板测试用户配置生成
# 1. 为testuser用户启用所有新协议
# 2. 生成订阅链接和配置文件
# 3. 验证配置正确性

# Hysteria2客户端配置生成 (将创建独立文档)
```

#### ☐ 12. 提交所有变更到Git
```bash
# 在本地项目目录执行：
cd /Users/bypasser/claude-project/0908/marzban-proxy-system

# 添加所有新文档
git add docs/execution/*.md
git add REALITY_SHUTDOWN_EXECUTION_PLAN.md
git add *.md

# 提交变更
git commit -m "停用Reality协议 + 部署5种替代协议方案

- 停用US-Reality(8443)避免GFW识别风险  
- 新增Trojan+WebSocket(2088)抗DPI检测
- 新增Trojan+gRPC(2089)高并发HTTP/2伪装
- 新增VLESS+WebSocket(2084)轻量级传输
- 新增Shadowsocks2022(1081)现代AEAD加密
- 独立部署Hysteria2(8080)QUIC高性能协议
- 创建完整执行文档和操作手册

协议矩阵: 3/4 → 7/7 全部可用"

# 推送到远程仓库 (如果配置了)
git push origin main
```

---

## ⚠️ **风险控制和应急方案**

### 紧急回滚脚本
```bash
#!/bin/bash
# emergency_rollback.sh

echo "🚨 执行紧急回滚..."

# 恢复配置文件
LATEST_BACKUP=$(docker exec marzban-marzban-1 ls -t /var/lib/xray/config.json.*.backup | head -1)
docker exec marzban-marzban-1 cp "$LATEST_BACKUP" /var/lib/xray/config.json

# 重启服务
docker restart marzban-marzban-1

# 停止Hysteria2
sudo systemctl stop hysteria2

echo "✅ 回滚完成，系统恢复到原始状态"
```

### 检查点验证
```bash
# 每个阶段完成后执行：
validate_system() {
    echo "🔍 系统健康检查..."
    
    # 容器状态
    docker ps | grep -q marzban-marzban-1 || { echo "❌ Marzban容器异常"; return 1; }
    
    # 配置文件格式
    docker exec marzban-marzban-1 jq empty /var/lib/xray/config.json || { echo "❌ 配置文件JSON格式错误"; return 1; }
    
    # 面板访问
    curl -s -I https://panel.just-play.fun/dashboard/ | grep -q "200 OK" || { echo "❌ 面板访问异常"; return 1; }
    
    echo "✅ 系统状态正常"
    return 0
}
```

---

## 📊 **执行进度跟踪**

### 执行清单
- [ ] **阶段一完成**: Reality协议安全停用
- [ ] **阶段二完成**: 4种新协议部署  
- [ ] **阶段三完成**: Hysteria2独立部署
- [ ] **阶段四完成**: 文档记录和Git提交

### 最终目标验证
```yaml
预期结果:
  ✅ US-VLESS (2083): 保持正常
  ✅ US-Trojan (2087): 保持正常  
  ✅ US-Shadow (1080): 保持正常
  ➕ US-Trojan-WS (2088): 新增成功
  ➕ US-Trojan-gRPC (2089): 新增成功
  ➕ US-VLESS-WS (2084): 新增成功
  ➕ US-SS2022 (1081): 新增成功
  ➕ US-Hysteria2 (8080): 独立部署成功
  ❌ US-Reality (8443): 已安全停用

总计: 7/7协议可用 (成功率100%)
```

---

**文档状态**: ✅ 完整  
**执行准备**: ✅ 就绪  
**风险评估**: 🟢 可控  
**预期时间**: ⏱️ 2.5小时  

*准备开始执行 Reality 协议停用和替代方案部署...*