# Hysteria2独立部署指南
# Hysteria2 Independent Deployment Guide

**创建时间**: 2025-09-09 12:30  
**协议版本**: Hysteria2 Latest  
**部署方式**: 独立于Marzban系统  

---

## 🎯 **Hysteria2概述**

### 为什么选择Hysteria2
- **QUIC协议**: 基于UDP的现代传输协议，延迟更低
- **弱网优化**: 在网络质量差的环境下性能提升明显
- **双重加速**: 拥塞控制和多路复用双重优化
- **强混淆**: 内置Salamander混淆，抗检测能力强

### 部署策略
- **独立运行**: 不依赖Marzban，避免相互影响
- **系统服务**: 使用systemd管理，开机自启
- **证书复用**: 使用Marzban的TLS证书
- **端口分离**: 8080端口独立监听

---

## 🔧 **完整部署步骤**

### 1. 服务器环境准备

#### SSH连接服务器
```bash
# 连接GCP服务器
gcloud compute ssh instance-20250905-151106

# 确认当前用户权限
sudo whoami
```

#### 系统依赖检查
```bash
# 确认系统版本
cat /etc/os-release

# 检查防火墙状态
sudo ufw status

# 检查现有端口占用
ss -tlnp | grep :8080
```

### 2. Hysteria2安装

#### 创建专用用户
```bash
# 创建hysteria2系统用户
sudo useradd -r -s /bin/false -m hysteria2

# 验证用户创建成功
id hysteria2
```

#### 下载和安装二进制文件
```bash
# 下载最新版Hysteria2
sudo wget https://download.hysteria.network/app/latest/hysteria-linux-amd64 -O /usr/local/bin/hysteria2

# 设置执行权限
sudo chmod +x /usr/local/bin/hysteria2

# 验证安装
/usr/local/bin/hysteria2 version
```

#### 创建配置目录
```bash
# 创建配置目录
sudo mkdir -p /etc/hysteria2
sudo mkdir -p /var/log/hysteria2

# 设置目录权限
sudo chown hysteria2:hysteria2 /etc/hysteria2
sudo chown hysteria2:hysteria2 /var/log/hysteria2
```

### 3. 配置文件创建

#### 主配置文件
```bash
# 创建Hysteria2主配置文件
sudo tee /etc/hysteria2/config.yaml > /dev/null << 'EOF'
# Hysteria2 服务器配置
# Server: instance-20250905-151106
# Port: 8080 (QUIC/UDP)

listen: :8080

# TLS证书配置 (复用Marzban证书)
tls:
  cert: /var/lib/marzban/certs/fullchain.pem
  key: /var/lib/marzban/certs/privkey.pem

# 认证配置
auth:
  type: password
  password: "HysteriaSecure2025!@#"

# 流量伪装配置
masquerade:
  type: proxy
  proxy:
    url: https://www.google.com
    rewriteHost: true

# QUIC协议优化参数
quic:
  initStreamReceiveWindow: 26843545      # 26MB 流接收窗口
  maxStreamReceiveWindow: 26843545       # 26MB 最大流接收窗口
  initConnReceiveWindow: 67108864        # 64MB 连接接收窗口
  maxConnReceiveWindow: 67108864         # 64MB 最大连接接收窗口
  maxIdleTimeout: 30s                    # 30秒空闲超时
  maxIncomingStreams: 1024               # 最大传入流数量
  disablePathMTUDiscovery: false         # 启用路径MTU发现

# 混淆配置 (增强安全性)
obfs:
  type: salamander
  salamander:
    password: "ObfsSecretKey2025!@#"

# 带宽限制配置
bandwidth:
  up: 1 gbps                             # 上行带宽限制
  down: 1 gbps                           # 下行带宽限制

# 日志配置
logging:
  level: info
  file: /var/log/hysteria2/hysteria2.log
  maxSize: 50                            # 50MB
  maxBackups: 3
  maxAge: 7                              # 7天

# 性能优化
resolver:
  type: https
  https:
    addr: 1.1.1.1:443
    timeout: 10s

# ACL规则 (可选)
acl:
  inline:
    - reject(geoip:cn)                   # 拒绝中国大陆IP直连
    - reject(geosite:cn)                 # 拒绝中国大陆网站直连
EOF
```

#### 设置配置文件权限
```bash
# 设置配置文件权限和所有者
sudo chown hysteria2:hysteria2 /etc/hysteria2/config.yaml
sudo chmod 600 /etc/hysteria2/config.yaml

# 验证配置文件格式
sudo -u hysteria2 /usr/local/bin/hysteria2 server -c /etc/hysteria2/config.yaml -t
```

### 4. 系统服务配置

#### 创建systemd服务文件
```bash
# 创建Hysteria2系统服务
sudo tee /etc/systemd/system/hysteria2.service > /dev/null << 'EOF'
[Unit]
Description=Hysteria2 Proxy Server
Documentation=https://v2.hysteria.network/
After=network.target network-online.target nss-lookup.target
Wants=network-online.target

[Service]
Type=simple
ExecStart=/usr/local/bin/hysteria2 server -c /etc/hysteria2/config.yaml
ExecReload=/bin/kill -HUP $MAINPID
Restart=always
RestartSec=5
User=hysteria2
Group=hysteria2

# 安全配置
NoNewPrivileges=true
PrivateTmp=true
PrivateDevices=true
ProtectHome=true
ProtectSystem=strict
ReadWritePaths=/var/log/hysteria2

# 资源限制
LimitNOFILE=65536
LimitNPROC=32768

[Install]
WantedBy=multi-user.target
EOF
```

#### 启动和启用服务
```bash
# 重新加载systemd配置
sudo systemctl daemon-reload

# 启用Hysteria2服务（开机自启）
sudo systemctl enable hysteria2

# 启动Hysteria2服务
sudo systemctl start hysteria2

# 检查服务状态
sudo systemctl status hysteria2
```

### 5. 防火墙配置

#### UFW防火墙规则
```bash
# 检查UFW状态
sudo ufw status

# 允许Hysteria2端口（UDP 8080）
sudo ufw allow 8080/udp comment "Hysteria2 QUIC"

# 重新加载防火墙规则
sudo ufw reload

# 验证规则添加成功
sudo ufw status numbered | grep 8080
```

#### iptables规则（备用）
```bash
# 如果使用iptables而非UFW
sudo iptables -A INPUT -p udp --dport 8080 -j ACCEPT
sudo iptables-save | sudo tee /etc/iptables/rules.v4
```

### 6. 服务验证

#### 检查服务运行状态
```bash
# 详细服务状态
sudo systemctl status hysteria2 -l

# 查看服务日志
sudo journalctl -u hysteria2 -f --no-pager

# 检查端口监听
sudo ss -tulnp | grep :8080

# 预期输出: udp UNCONN 0 0 :::8080 :::* users:(("hysteria2",pid=XXXX,fd=X))
```

#### 进程和资源检查
```bash
# 查看Hysteria2进程
ps aux | grep hysteria2

# 检查内存使用
sudo systemctl show hysteria2 --property=MemoryCurrent

# 查看文件描述符使用
sudo lsof -p $(pgrep hysteria2) | wc -l
```

---

## 📱 **客户端配置生成**

### 客户端配置文件
```yaml
# hysteria2-client.yaml
# 客户端连接配置

# 服务器信息
server: 34.44.45.144:8080              # 替换为实际服务器IP

# 认证信息
auth: "HysteriaSecure2025!@#"

# TLS配置
tls:
  sni: www.google.com                   # SNI伪装域名
  insecure: false                       # 验证证书有效性

# QUIC协议参数（与服务器对应）
quic:
  initStreamReceiveWindow: 26843545
  maxStreamReceiveWindow: 26843545
  initConnReceiveWindow: 67108864
  maxConnReceiveWindow: 67108864

# 混淆配置（必须与服务器一致）
obfs:
  type: salamander
  salamander:
    password: "ObfsSecretKey2025!@#"

# 本地代理配置
socks5:
  listen: 127.0.0.1:1080               # SOCKS5代理地址

http:
  listen: 127.0.0.1:8080               # HTTP代理地址

# 客户端优化
fastOpen: true
lazy: false

# 重连配置  
retry: 3
retryInterval: 5s
```

### 客户端连接测试配置
```yaml
# hysteria2-test.yaml  
# 简化的测试配置

server: 34.44.45.144:8080
auth: "HysteriaSecure2025!@#"

tls:
  sni: www.google.com
  
socks5:
  listen: 127.0.0.1:1080

# 测试模式配置
bandwidth:
  up: 100 mbps
  down: 100 mbps
```

---

## 🔧 **运维管理命令**

### 服务管理
```bash
# 启动服务
sudo systemctl start hysteria2

# 停止服务  
sudo systemctl stop hysteria2

# 重启服务
sudo systemctl restart hysteria2

# 查看状态
sudo systemctl status hysteria2

# 查看日志
sudo journalctl -u hysteria2 -f
```

### 配置更新
```bash
# 修改配置后重新加载
sudo systemctl edit hysteria2 --full

# 或者直接编辑配置文件
sudo nano /etc/hysteria2/config.yaml

# 验证配置
sudo -u hysteria2 /usr/local/bin/hysteria2 server -c /etc/hysteria2/config.yaml -t

# 重启应用配置
sudo systemctl restart hysteria2
```

### 性能监控
```bash
# 实时查看连接状态
sudo ss -tupln | grep :8080

# 查看网络流量
sudo iftop -i eth0

# 系统资源监控
htop

# Hysteria2特定统计
sudo journalctl -u hysteria2 --since "1 hour ago" | grep -E "(connected|disconnected|traffic)"
```

---

## 🚨 **故障排除**

### 常见问题

#### 1. 服务启动失败
```bash
# 问题: 服务无法启动
# 排查步骤:
sudo systemctl status hysteria2 -l
sudo journalctl -u hysteria2 --no-pager

# 常见原因:
# - 证书文件路径错误
# - 配置文件格式错误
# - 端口已被占用
# - 用户权限问题
```

#### 2. 端口连接问题
```bash
# 问题: 客户端无法连接
# 排查命令:
sudo ss -tulnp | grep :8080
sudo ufw status
sudo iptables -L | grep 8080

# 测试端口连通性:
nc -u -v 34.44.45.144 8080
```

#### 3. 证书相关错误
```bash
# 问题: TLS握手失败
# 检查证书:
sudo openssl x509 -in /var/lib/marzban/certs/fullchain.pem -text -noout
sudo openssl rsa -in /var/lib/marzban/certs/privkey.pem -check

# 检查证书权限:
ls -la /var/lib/marzban/certs/
```

#### 4. 性能问题
```bash
# 问题: 连接速度慢
# 检查系统资源:
top -p $(pgrep hysteria2)
sudo iotop -p $(pgrep hysteria2)

# 调整QUIC参数:
# 编辑 /etc/hysteria2/config.yaml 中的 quic 配置段
```

### 日志分析
```bash
# 查看错误日志
sudo journalctl -u hysteria2 -p err

# 查看最近连接
sudo journalctl -u hysteria2 --since "10 minutes ago" | grep -E "(accept|close)"

# 统计连接数
sudo journalctl -u hysteria2 --since "1 hour ago" | grep "new connection" | wc -l
```

---

## 📊 **性能优化建议**

### 系统级优化
```bash
# 增加文件描述符限制
echo "hysteria2 soft nofile 65536" | sudo tee -a /etc/security/limits.conf
echo "hysteria2 hard nofile 65536" | sudo tee -a /etc/security/limits.conf

# 网络参数调优
echo "net.core.rmem_max = 134217728" | sudo tee -a /etc/sysctl.conf
echo "net.core.wmem_max = 134217728" | sudo tee -a /etc/sysctl.conf
sudo sysctl -p
```

### Hysteria2参数调优
```yaml
# 高性能配置建议
quic:
  initStreamReceiveWindow: 67108864      # 64MB
  maxStreamReceiveWindow: 67108864       # 64MB  
  initConnReceiveWindow: 134217728       # 128MB
  maxConnReceiveWindow: 134217728        # 128MB
  maxIncomingStreams: 2048               # 增加并发流
```

---

## 🔒 **安全强化**

### 访问控制
```bash
# 限制SSH访问（可选）
sudo ufw limit ssh

# 禁用不必要的服务
sudo systemctl disable apache2 2>/dev/null || true
sudo systemctl disable nginx 2>/dev/null || true
```

### 日志监控
```bash
# 设置日志轮转
sudo tee /etc/logrotate.d/hysteria2 > /dev/null << 'EOF'
/var/log/hysteria2/*.log {
    daily
    missingok
    rotate 7
    compress
    delaycompress
    notifempty
    copytruncate
    postrotate
        systemctl reload hysteria2 > /dev/null 2>&1 || true
    endscript
}
EOF
```

---

**部署状态**: ✅ 就绪  
**服务端口**: UDP 8080  
**认证密码**: HysteriaSecure2025!@#  
**混淆密钥**: ObfsSecretKey2025!@#  

*Hysteria2独立部署完成，与Marzban系统并行运行*