# 协议配置详细指南
# Protocol Configuration Detailed Guide

**创建时间**: 2025-09-09 12:15  
**适用版本**: Marzban v0.8.4 + Xray v24.12.31  

---

## 🎯 **配置概述**

本指南详细说明如何在Marzban面板中配置各种代理协议，替代已停用的Reality协议。

### 配置方式
- **主要方法**: 通过Marzban Web面板的Core Settings
- **备用方法**: 直接编辑Xray配置文件
- **推荐**: 优先使用面板配置，便于管理和维护

---

## 🔧 **Trojan + WebSocket 配置**

### 协议特点
- **端口**: 2088
- **传输**: WebSocket over TLS
- **伪装**: 完美模拟HTTPS WebSocket流量
- **抗检测**: 极强，难以识别

### 配置步骤

#### 1. 访问Marzban面板
```bash
URL: https://panel.just-play.fun/dashboard/
用户名: admin
密码: admin123
```

#### 2. 进入Core Settings
1. 登录后点击侧边栏 "Core Settings"
2. 找到 "Inbounds" 配置区域
3. 点击 "Add New Inbound" 或编辑现有配置

#### 3. 添加Trojan WebSocket配置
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
      "certificates": [
        {
          "certificateFile": "/var/lib/marzban/certs/fullchain.pem",
          "keyFile": "/var/lib/marzban/certs/privkey.pem"
        }
      ],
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
  "sniffing": {
    "enabled": true,
    "destOverride": ["http", "tls"]
  },
  "tag": "US-Trojan-WS"
}
```

#### 4. 参数说明
- **port**: 2088 (避免与现有端口冲突)
- **serverName**: www.cloudflare.com (高流量域名伪装)
- **path**: /trojan-ws-path (WebSocket路径，可自定义)
- **User-Agent**: 模拟真实浏览器请求头

---

## ⚡ **Trojan + gRPC 配置**

### 协议特点
- **端口**: 2089
- **传输**: gRPC over TLS (HTTP/2)
- **伪装**: 模拟gRPC服务调用
- **性能**: 支持多路复用，高并发

### 配置内容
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
      "certificates": [
        {
          "certificateFile": "/var/lib/marzban/certs/fullchain.pem",
          "keyFile": "/var/lib/marzban/certs/privkey.pem"
        }
      ],
      "alpn": ["h2", "http/1.1"]
    },
    "grpcSettings": {
      "serviceName": "TrojanGrpcService",
      "multiMode": true,
      "idle_timeout": 60,
      "health_check_timeout": 20,
      "permit_without_stream": false
    }
  },
  "sniffing": {
    "enabled": true,
    "destOverride": ["http", "tls"]
  },
  "tag": "US-Trojan-gRPC"
}
```

### 关键参数
- **serviceName**: TrojanGrpcService (gRPC服务名)
- **multiMode**: true (启用多路复用)
- **alpn**: ["h2", "http/1.1"] (支持HTTP/2)

---

## 🚀 **VLESS + WebSocket 配置**

### 协议特点
- **端口**: 2084
- **传输**: WebSocket over TLS
- **优势**: 轻量级协议，资源占用少
- **兼容**: 广泛的客户端支持

### 配置内容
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
      "certificates": [
        {
          "certificateFile": "/var/lib/marzban/certs/fullchain.pem",
          "keyFile": "/var/lib/marzban/certs/privkey.pem"
        }
      ]
    },
    "wsSettings": {
      "path": "/vless-ws-path",
      "headers": {
        "Host": "www.microsoft.com"
      }
    }
  },
  "sniffing": {
    "enabled": true,
    "destOverride": ["http", "tls"]
  },
  "tag": "US-VLESS-WS"
}
```

### 配置要点
- **decryption**: "none" (VLESS协议特有)
- **path**: /vless-ws-path (与Trojan使用不同路径)
- **serverName**: www.microsoft.com (分散域名风险)

---

## 🔐 **Shadowsocks 2022 配置**

### 协议特点
- **端口**: 1081
- **加密**: 2022-blake3-aes-256-gcm (最新AEAD)
- **安全**: 抗重放攻击，固定盐值
- **性能**: Blake3哈希算法，高效加密

### 密码生成
```bash
# 生成SS2022专用密码
docker exec -it marzban-marzban-1 openssl rand -base64 32
# 示例输出: dGVzdHBhc3N3b3JkMTIzNDU2Nzg5MGFiY2RlZmdoaWprbA==
```

### 配置内容
```json
{
  "port": 1081,
  "protocol": "shadowsocks",
  "settings": {
    "method": "2022-blake3-aes-256-gcm",
    "password": "dGVzdHBhc3N3b3JkMTIzNDU2Nzg5MGFiY2RlZmdoaWprbA==",
    "clients": [],
    "network": "tcp,udp"
  },
  "streamSettings": {
    "sockopt": {
      "tcpFastOpen": true,
      "tcpNoDelay": true
    }
  },
  "sniffing": {
    "enabled": true,
    "destOverride": ["http", "tls"]
  },
  "tag": "US-SS2022"
}
```

### 重要说明
- **method**: 必须使用2022系列加密方法
- **password**: 使用Base64编码的32字节随机密码
- **network**: 同时支持TCP和UDP

---

## 🎛️ **面板操作步骤**

### 1. 批量添加配置
```bash
操作流程:
1. 登录面板 → Core Settings
2. 滚动到Inbounds配置区域
3. 将JSON配置粘贴到配置框
4. 点击"Save Config"保存
5. 重启Core服务使配置生效
```

### 2. 验证配置生效
```bash
# SSH到服务器验证端口监听
docker exec -it marzban-marzban-1 netstat -tlnp | grep -E ":(2088|2089|2084|1081) "

# 预期输出应显示这些端口处于LISTEN状态
```

### 3. 用户协议启用
```bash
用户配置步骤:
1. 面板 → Users → 选择用户(testuser)
2. 编辑用户 → Inbounds设置  
3. 勾选新增的协议:
   ✅ US-Trojan-WS
   ✅ US-Trojan-gRPC  
   ✅ US-VLESS-WS
   ✅ US-SS2022
4. 保存用户配置
```

---

## 🔧 **配置文件直接编辑方法**

### 备用配置方式
如果面板配置出现问题，可以直接编辑配置文件：

```bash
# 1. 备份现有配置
docker exec -it marzban-marzban-1 cp /var/lib/xray/config.json /var/lib/xray/config.json.backup

# 2. 编辑配置文件
docker exec -it marzban-marzban-1 vi /var/lib/xray/config.json

# 3. 添加新的inbound配置到inbounds数组中
# 4. 验证JSON格式
docker exec -it marzban-marzban-1 jq empty /var/lib/xray/config.json

# 5. 重启服务
docker restart marzban-marzban-1
```

---

## ⚠️ **常见问题和解决方案**

### 1. 端口冲突
```bash
问题: 端口已被占用
解决: netstat -tlnp | grep :PORT 检查占用进程
```

### 2. 证书路径错误
```bash
问题: TLS证书文件找不到
解决: 确认证书路径 /var/lib/marzban/certs/ 存在
检查: docker exec -it marzban-marzban-1 ls -la /var/lib/marzban/certs/
```

### 3. JSON格式错误
```bash
问题: 配置保存失败
解决: 使用jq工具验证JSON格式
命令: echo 'CONFIG_JSON' | jq empty
```

### 4. 服务未重启
```bash
问题: 配置不生效
解决: 确保重启了Marzban服务
命令: docker restart marzban-marzban-1
```

---

## 📊 **配置完成验证**

### 端口监听检查
```bash
# 检查所有新端口是否正常监听
expected_ports="2088 2089 2084 1081"
for port in $expected_ports; do
    if docker exec -it marzban-marzban-1 netstat -tlnp | grep -q ":$port "; then
        echo "✅ 端口 $port 正常监听"
    else
        echo "❌ 端口 $port 未监听"
    fi
done
```

### 协议功能测试
```bash
# 通过面板生成用户配置
# 1. 用户管理 → testuser → 获取订阅链接
# 2. 下载配置文件验证包含新协议
# 3. 客户端连接测试每个协议
```

---

**配置指南状态**: ✅ 完整  
**适用场景**: Marzban v0.8.4 + Xray v24.12.31  
**更新日期**: 2025-09-09  

*所有配置均基于Marzban官方文档和最佳实践*