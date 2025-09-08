# Marzban协议配置修复指南
# Marzban Protocol Configuration Fix Guide

## 🚨 问题诊断 - Protocol Configuration Issue

### 发现的问题
- **问题**: 用户只能获得Shadowsocks协议，无法获得vless和trojan协议
- **根本原因**: 默认xray_config.json只配置了Shadowsocks TCP inbound
- **影响范围**: 所有用户都无法使用vless和trojan协议

### 当前配置状态
```yaml
现有inbound:
  - Shadowsocks TCP (端口1080) ✅ 正常工作

缺少inbound:
  - VLESS Reality (端口8443) ❌ 未配置
  - VLESS TLS (端口2083) ❌ 未配置  
  - Trojan TLS (端口2087) ❌ 未配置
```

---

## 🔧 解决方案 - Configuration Fix Solutions

### 方案1: 通过面板添加inbound配置 (推荐)

#### 步骤1: 准备完整配置
使用项目中的 `marzban-complete-xray-config.json` 文件，包含以下inbound:

```json
{
  "inbounds": [
    {
      "port": 1080,
      "protocol": "shadowsocks", 
      "tag": "Shadowsocks TCP"
    },
    {
      "port": 8443,
      "protocol": "vless",
      "streamSettings": {
        "security": "reality",
        "realitySettings": {
          "dest": "speed.cloudflare.com:443",
          "serverNames": ["speed.cloudflare.com"]
        }
      },
      "tag": "VLESS Reality"
    },
    {
      "port": 2083, 
      "protocol": "vless",
      "streamSettings": {
        "security": "tls",
        "tlsSettings": {
          "serverName": "panel.just-play.fun"
        }
      },
      "tag": "VLESS TLS"
    },
    {
      "port": 2087,
      "protocol": "trojan",
      "streamSettings": {
        "security": "tls", 
        "tlsSettings": {
          "serverName": "panel.just-play.fun"
        }
      },
      "tag": "Trojan TLS"
    }
  ]
}
```

#### 步骤2: 通过面板应用配置
```bash
# 1. 登录Marzban面板
访问: https://panel.just-play.fun/dashboard/

# 2. 进入核心设置
点击 "core settings" 按钮

# 3. 替换配置
复制完整的xray配置到配置编辑器中

# 4. 保存并重启
点击 "保存" 然后 "重启核心"
```

### 方案2: 服务器端文件替换

#### 通过命令行操作
```bash
# 1. 连接服务器
gcloud compute ssh instance-20250905-151106

# 2. 备份现有配置
sudo cp /var/lib/marzban/xray_config.json /var/lib/marzban/xray_config.json.backup

# 3. 上传新配置文件
# (需要先将配置文件上传到服务器)
gcloud compute scp marzban-complete-xray-config.json instance-20250905-151106:/tmp/

# 4. 替换配置文件
sudo cp /tmp/marzban-complete-xray-config.json /var/lib/marzban/xray_config.json

# 5. 重启服务
sudo marzban restart
```

---

## 🔑 关键配置要点 - Key Configuration Points

### Reality协议配置
```json
{
  "port": 8443,
  "protocol": "vless", 
  "streamSettings": {
    "security": "reality",
    "realitySettings": {
      "dest": "speed.cloudflare.com:443",
      "serverNames": ["speed.cloudflare.com"],
      "privateKey": "自动生成",
      "shortIds": ["自动生成"]
    }
  }
}
```

### TLS协议配置  
```json
{
  "streamSettings": {
    "security": "tls",
    "tlsSettings": {
      "serverName": "panel.just-play.fun",
      "certificates": [
        {
          "certificateFile": "/var/lib/marzban/certs/fullchain.pem",
          "keyFile": "/var/lib/marzban/certs/key.pem"
        }
      ]
    }
  }
}
```

### 端口分配策略
```yaml
端口分配:
  8443: VLESS Reality (主要协议，抗检测)
  2083: VLESS TLS (备用协议，高兼容性)  
  2087: Trojan TLS (兜底协议，稳定性)
  1080: Shadowsocks TCP (原有协议，保持兼容)
```

---

## 🧪 验证步骤 - Verification Steps

### 1. 端口监听验证
```bash
# 检查所有协议端口是否监听
sudo netstat -tlnp | grep -E '8443|2083|2087|1080'

# 预期输出：四个端口都在监听
```

### 2. 用户协议验证  
```bash
# 创建新测试用户
sudo marzban cli user create --username testuser2

# 检查用户可用协议
sudo marzban cli user show --username testuser2

# 预期：显示vless, trojan, shadowsocks协议
```

### 3. 订阅链接验证
```bash
# 获取包含多协议的订阅配置
sudo marzban cli subscription get-config --username testuser2 --format v2ray

# 预期：包含多个协议的节点配置
```

---

## 📋 完成清单 - Completion Checklist

### 配置前检查
- [ ] 备份现有xray_config.json文件
- [ ] 确认SSL证书路径正确
- [ ] 验证面板访问正常

### 配置应用
- [ ] 添加VLESS Reality inbound (端口8443)
- [ ] 添加VLESS TLS inbound (端口2083)
- [ ] 添加Trojan TLS inbound (端口2087)
- [ ] 保持Shadowsocks TCP inbound (端口1080)

### 配置后验证
- [ ] 重启Xray核心服务
- [ ] 验证所有端口正常监听
- [ ] 创建测试用户验证多协议分配
- [ ] 生成订阅链接验证多协议节点
- [ ] 使用客户端测试连接性

---

## 🚨 注意事项 - Important Notes

### 安全考虑
- Reality协议的privateKey和shortIds会自动生成
- 确保TLS证书路径正确且有效
- 所有协议都应使用相同的证书文件

### 性能优化
- Reality协议性能最佳，建议作为主要协议
- 根据网络环境选择合适的协议作为备用
- 监控内存使用，多协议会增加资源消耗

### 故障排除
- 如果Reality协议无法工作，检查serverNames配置
- 如果TLS协议连接失败，验证证书有效性
- 端口冲突时检查防火墙和其他服务占用

---

**实施优先级**: 🔴 高 - 核心功能需求  
**预计耗时**: 20-30分钟  
**成功标准**: 用户可获得所有四种协议的节点配置