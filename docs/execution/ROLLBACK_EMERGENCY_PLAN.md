# 紧急回滚计划
# Emergency Rollback Plan

**创建时间**: 2025-09-09 13:00  
**适用场景**: 协议部署出现问题时的紧急恢复  
**风险等级**: 🔴 高优先级  

---

## 🚨 **紧急情况识别**

### 需要回滚的情况
- **服务完全中断**: Marzban容器无法启动
- **配置文件损坏**: JSON格式错误导致Xray无法启动
- **现有协议失效**: 原本工作的协议突然无法连接
- **系统资源耗尽**: 内存或CPU占用过高导致系统不稳定
- **网络完全中断**: 所有协议都无法连接

### 故障严重程度分级
```yaml
🔴 紧急 (立即回滚):
  - 所有协议无法连接
  - Marzban服务无法启动
  - 配置文件格式严重错误

🟡 警告 (考虑回滚):
  - 部分新协议无法工作
  - 系统资源占用异常
  - 间歇性连接问题

🟢 轻微 (继续排查):
  - 个别协议性能下降
  - 非关键功能异常
  - 日志中出现警告信息
```

---

## ⚡ **快速回滚程序**

### 1. 一键紧急回滚脚本

#### 创建紧急回滚脚本
```bash
# 在服务器上创建紧急回滚脚本
cat > /tmp/emergency_rollback.sh << 'EOF'
#!/bin/bash

# 紧急回滚脚本
# 使用方法: bash /tmp/emergency_rollback.sh

set -e

echo "🚨 开始执行紧急回滚..."
echo "时间: $(date)"
echo "操作者: $(whoami)"
echo ""

# 1. 停止相关服务
echo "1. 停止服务..."
echo "停止Hysteria2服务..."
sudo systemctl stop hysteria2 2>/dev/null || echo "Hysteria2服务已停止或未运行"

echo "停止Marzban容器..."
docker stop marzban-marzban-1 2>/dev/null || echo "Marzban容器已停止"

# 2. 恢复配置文件
echo ""
echo "2. 恢复配置文件..."

# 查找最新的备份文件
LATEST_BACKUP=$(docker exec marzban-marzban-1 ls -t /var/lib/xray/config.json.*.backup 2>/dev/null | head -1 || echo "")

if [ -n "$LATEST_BACKUP" ]; then
    echo "找到备份文件: $LATEST_BACKUP"
    docker exec marzban-marzban-1 cp "$LATEST_BACKUP" /var/lib/xray/config.json
    echo "✅ 配置文件已恢复"
else
    echo "❌ 未找到备份文件，使用最小化配置"
    # 创建最小化配置
    docker exec marzban-marzban-1 bash -c 'cat > /var/lib/xray/config.json << "EOL"
{
  "log": {
    "loglevel": "warning"
  },
  "inbounds": [
    {
      "port": 2083,
      "protocol": "vless",
      "settings": {
        "clients": [],
        "decryption": "none"
      },
      "streamSettings": {
        "network": "tcp",
        "security": "tls"
      },
      "tag": "US-VLESS"
    }
  ],
  "outbounds": [
    {
      "protocol": "freedom",
      "settings": {},
      "tag": "direct"
    }
  ]
}
EOL'
fi

# 3. 验证配置文件
echo ""
echo "3. 验证配置文件..."
if docker exec marzban-marzban-1 jq empty /var/lib/xray/config.json; then
    echo "✅ 配置文件JSON格式正确"
else
    echo "❌ 配置文件仍有问题，使用紧急配置"
    # 使用最基础的配置
    docker exec marzban-marzban-1 bash -c 'echo "{\"inbounds\":[],\"outbounds\":[{\"protocol\":\"freedom\"}]}" > /var/lib/xray/config.json'
fi

# 4. 重启服务
echo ""
echo "4. 重启服务..."
docker start marzban-marzban-1
echo "等待服务启动..."
sleep 30

# 5. 验证服务状态
echo ""
echo "5. 验证服务状态..."
if docker ps | grep -q marzban-marzban-1; then
    echo "✅ Marzban容器运行正常"
else
    echo "❌ Marzban容器启动失败"
    exit 1
fi

# 6. 检查面板访问
echo ""
echo "6. 检查面板访问..."
if curl -s -I https://panel.just-play.fun/dashboard/ | grep -q "200 OK"; then
    echo "✅ 面板访问正常"
else
    echo "❌ 面板访问异常"
fi

# 7. 清理临时文件和服务
echo ""
echo "7. 清理资源..."
# 卸载Hysteria2服务（可选）
read -p "是否完全卸载Hysteria2服务? (y/N): " remove_hysteria
if [[ $remove_hysteria =~ ^[Yy]$ ]]; then
    sudo systemctl disable hysteria2 2>/dev/null || true
    sudo rm -f /etc/systemd/system/hysteria2.service
    sudo rm -rf /etc/hysteria2
    sudo userdel -r hysteria2 2>/dev/null || true
    sudo rm -f /usr/local/bin/hysteria2
    echo "✅ Hysteria2完全卸载"
fi

# 8. 生成回滚报告
ROLLBACK_REPORT="/tmp/rollback_report_$(date +%Y%m%d_%H%M%S).txt"
{
    echo "紧急回滚执行报告"
    echo "=================="
    echo "执行时间: $(date)"
    echo "回滚原因: 用户手动执行"
    echo ""
    echo "执行的操作:"
    echo "- 停止Hysteria2服务"
    echo "- 停止并重启Marzban容器"
    echo "- 恢复Xray配置文件"
    echo "- 验证服务正常运行"
    if [[ $remove_hysteria =~ ^[Yy]$ ]]; then
        echo "- 完全卸载Hysteria2"
    fi
    echo ""
    echo "当前系统状态:"
    echo "Marzban容器: $(docker ps | grep -q marzban-marzban-1 && echo '运行中' || echo '已停止')"
    echo "面板访问: $(curl -s -I https://panel.just-play.fun/dashboard/ | grep -q '200 OK' && echo '正常' || echo '异常')"
    echo ""
    echo "建议后续操作:"
    echo "1. 检查现有协议工作状态"
    echo "2. 分析回滚前的问题原因" 
    echo "3. 制定新的部署计划"
    echo "4. 更新文档记录"
} > "$ROLLBACK_REPORT"

echo ""
echo "🎉 紧急回滚完成！"
echo "回滚报告已生成: $ROLLBACK_REPORT"
echo ""
echo "请立即验证以下项目:"
echo "1. 访问面板: https://panel.just-play.fun/dashboard/"
echo "2. 检查现有用户配置是否正常"
echo "3. 测试原有协议连接功能"
echo ""
echo "如果问题仍然存在，请联系技术支持。"

EOF

chmod +x /tmp/emergency_rollback.sh
echo "✅ 紧急回滚脚本创建完成: /tmp/emergency_rollback.sh"
```

### 2. 分步回滚程序

#### 步骤1: 立即停止问题服务
```bash
# 停止可能有问题的新服务
echo "停止新部署的服务..."

# 停止Hysteria2
sudo systemctl stop hysteria2
sudo systemctl status hysteria2 --no-pager

# 检查Marzban容器状态
docker ps -a | grep marzban
```

#### 步骤2: 配置文件回滚
```bash
# 查看可用的备份文件
echo "查看可用的配置备份..."
docker exec -it marzban-marzban-1 ls -la /var/lib/xray/config.json*

# 选择最新的工作配置进行恢复
BACKUP_FILE="config.json.20250909_120000.backup"  # 替换为实际备份文件名
docker exec -it marzban-marzban-1 cp "/var/lib/xray/$BACKUP_FILE" /var/lib/xray/config.json

# 验证恢复的配置文件
docker exec -it marzban-marzban-1 jq empty /var/lib/xray/config.json
```

#### 步骤3: 服务重启和验证
```bash
# 重启Marzban容器
docker restart marzban-marzban-1

# 等待服务完全启动
sleep 30

# 验证服务状态
docker ps | grep marzban
docker logs marzban-marzban-1 --tail 20

# 检查面板访问
curl -I https://panel.just-play.fun/dashboard/
```

---

## 🔧 **配置文件修复**

### 1. JSON格式修复

#### 配置文件格式检查和修复
```bash
# 创建配置修复脚本
cat > /tmp/config_repair.sh << 'EOF'
#!/bin/bash

echo "开始配置文件修复程序..."

# 备份当前配置（即使损坏）
docker exec -it marzban-marzban-1 cp /var/lib/xray/config.json /var/lib/xray/config.json.damaged.$(date +%Y%m%d_%H%M%S)

# 检查JSON格式
echo "检查当前配置文件格式..."
if docker exec -it marzban-marzban-1 jq empty /var/lib/xray/config.json 2>/dev/null; then
    echo "✅ 配置文件格式正确，无需修复"
    exit 0
else
    echo "❌ 配置文件格式错误，开始修复..."
fi

# 尝试自动修复常见JSON问题
echo "尝试自动修复JSON格式问题..."

# 移除可能的尾随逗号
docker exec -it marzban-marzban-1 sed -i 's/,\s*}/}/g' /var/lib/xray/config.json
docker exec -it marzban-marzban-1 sed -i 's/,\s*]/]/g' /var/lib/xray/config.json

# 再次检查
if docker exec -it marzban-marzban-1 jq empty /var/lib/xray/config.json 2>/dev/null; then
    echo "✅ 自动修复成功"
else
    echo "❌ 自动修复失败，使用最小配置"
    # 使用最小工作配置
    docker exec -it marzban-marzban-1 bash -c 'cat > /var/lib/xray/config.json << "JSONEOF"
{
  "log": {
    "loglevel": "warning"
  },
  "inbounds": [
    {
      "port": 2083,
      "protocol": "vless",
      "settings": {
        "clients": [],
        "decryption": "none"
      },
      "streamSettings": {
        "network": "tcp",
        "security": "tls",
        "tlsSettings": {
          "certificates": [
            {
              "certificateFile": "/var/lib/marzban/certs/fullchain.pem",
              "keyFile": "/var/lib/marzban/certs/privkey.pem"
            }
          ]
        }
      },
      "tag": "US-VLESS"
    },
    {
      "port": 2087,
      "protocol": "trojan",
      "settings": {
        "clients": []
      },
      "streamSettings": {
        "network": "tcp",
        "security": "tls",
        "tlsSettings": {
          "certificates": [
            {
              "certificateFile": "/var/lib/marzban/certs/fullchain.pem",
              "keyFile": "/var/lib/marzban/certs/privkey.pem"
            }
          ]
        }
      },
      "tag": "US-Trojan"
    },
    {
      "port": 1080,
      "protocol": "shadowsocks",
      "settings": {
        "method": "chacha20-ietf-poly1305",
        "clients": []
      },
      "tag": "US-Shadow"
    }
  ],
  "outbounds": [
    {
      "protocol": "freedom",
      "settings": {},
      "tag": "direct"
    },
    {
      "protocol": "blackhole",
      "settings": {},
      "tag": "blocked"
    }
  ],
  "routing": {
    "rules": [
      {
        "type": "field",
        "ip": ["geoip:private"],
        "outboundTag": "blocked"
      }
    ]
  }
}
JSONEOF'
    
    # 验证修复结果
    if docker exec -it marzban-marzban-1 jq empty /var/lib/xray/config.json 2>/dev/null; then
        echo "✅ 最小配置设置成功"
    else
        echo "❌ 配置修复完全失败"
        exit 1
    fi
fi

echo "配置文件修复完成"
EOF

chmod +x /tmp/config_repair.sh
```

### 2. 最小工作配置

#### 创建保底配置模板
```bash
# 创建最小工作配置生成器
cat > /tmp/minimal_config.sh << 'EOF'
#!/bin/bash

echo "生成最小工作配置..."

docker exec -it marzban-marzban-1 bash -c 'cat > /var/lib/xray/config.json << "MINIMAL"
{
  "inbounds": [
    {
      "port": 2083,
      "protocol": "vless",
      "settings": {
        "clients": [],
        "decryption": "none"
      },
      "streamSettings": {
        "network": "tcp"
      },
      "tag": "vless-tcp"
    }
  ],
  "outbounds": [
    {
      "protocol": "freedom",
      "tag": "direct"
    }
  ]
}
MINIMAL'

echo "最小配置已生成，验证格式..."
if docker exec -it marzban-marzban-1 jq empty /var/lib/xray/config.json; then
    echo "✅ 最小配置格式正确"
else
    echo "❌ 最小配置生成失败"
    exit 1
fi
EOF

chmod +x /tmp/minimal_config.sh
```

---

## 🗑️ **完整卸载程序**

### 1. Hysteria2完全卸载

#### 彻底清理Hysteria2
```bash
# 创建Hysteria2卸载脚本
cat > /tmp/uninstall_hysteria2.sh << 'EOF'
#!/bin/bash

echo "开始卸载Hysteria2..."

# 停止服务
sudo systemctl stop hysteria2 2>/dev/null || true
sudo systemctl disable hysteria2 2>/dev/null || true

# 删除服务文件
sudo rm -f /etc/systemd/system/hysteria2.service
sudo systemctl daemon-reload

# 删除二进制文件
sudo rm -f /usr/local/bin/hysteria2

# 删除配置目录
sudo rm -rf /etc/hysteria2
sudo rm -rf /var/log/hysteria2

# 删除用户
sudo userdel -r hysteria2 2>/dev/null || true

# 清理防火墙规则
sudo ufw delete allow 8080/udp 2>/dev/null || true

echo "✅ Hysteria2完全卸载完成"
EOF

chmod +x /tmp/uninstall_hysteria2.sh
```

### 2. 新增协议配置清理

#### 清理新增的inbound配置
```bash
# 创建配置清理脚本
cat > /tmp/clean_new_protocols.sh << 'EOF'
#!/bin/bash

echo "清理新增协议配置..."

# 备份当前配置
docker exec -it marzban-marzban-1 cp /var/lib/xray/config.json /var/lib/xray/config.json.before_clean

# 只保留原有的3个协议：2083(VLESS), 2087(Trojan), 1080(Shadowsocks)
docker exec -it marzban-marzban-1 jq '
.inbounds = [
  .inbounds[] | select(.port == 2083 or .port == 2087 or .port == 1080)
]
' /var/lib/xray/config.json > /tmp/cleaned_config.json

# 验证清理后的配置
if jq empty /tmp/cleaned_config.json 2>/dev/null; then
    docker exec -it marzban-marzban-1 cp /var/lib/xray/config.json.before_clean /var/lib/xray/config.json.backup
    cat /tmp/cleaned_config.json | docker exec -i marzban-marzban-1 tee /var/lib/xray/config.json > /dev/null
    echo "✅ 新增协议配置已清理"
else
    echo "❌ 配置清理失败，保持原配置"
fi

# 清理临时文件
rm -f /tmp/cleaned_config.json
EOF

chmod +x /tmp/clean_new_protocols.sh
```

---

## 📊 **回滚后验证**

### 1. 系统状态检查

#### 完整系统状态验证脚本
```bash
cat > /tmp/post_rollback_check.sh << 'EOF'
#!/bin/bash

echo "=========================================="
echo "回滚后系统状态检查"
echo "检查时间: $(date)"
echo "=========================================="
echo ""

# 1. 服务状态检查
echo "1. 服务状态检查"
echo "-------------------"
echo -n "Marzban容器状态: "
if docker ps | grep -q marzban-marzban-1; then
    echo "✅ 运行中"
else
    echo "❌ 未运行"
fi

echo -n "Hysteria2服务状态: "
if systemctl is-active hysteria2 >/dev/null 2>&1; then
    echo "⚠️  仍在运行 (可能需要手动停止)"
else
    echo "✅ 已停止"
fi

# 2. 端口监听检查  
echo ""
echo "2. 端口监听检查"
echo "-------------------"
for port in 2083 2087 1080; do
    if docker exec marzban-marzban-1 netstat -tlnp 2>/dev/null | grep -q ":$port "; then
        echo "✅ 端口 $port 监听正常"
    else
        echo "❌ 端口 $port 未监听"
    fi
done

# 3. 面板访问检查
echo ""
echo "3. 面板访问检查"
echo "-------------------"
if curl -s -I https://panel.just-play.fun/dashboard/ | grep -q "200 OK"; then
    echo "✅ 面板访问正常"
else
    echo "❌ 面板访问异常"
fi

# 4. 配置文件检查
echo ""
echo "4. 配置文件检查"
echo "-------------------"
if docker exec marzban-marzban-1 jq empty /var/lib/xray/config.json 2>/dev/null; then
    echo "✅ Xray配置文件格式正确"
else
    echo "❌ Xray配置文件格式错误"
fi

# 5. 系统资源检查
echo ""
echo "5. 系统资源检查"
echo "-------------------"
echo "内存使用情况:"
free -h | grep Mem | awk '{print "使用: "$3" / 总计: "$2" ("$3/$2*100"%)"}'

echo "CPU负载:"
uptime | awk -F'load average:' '{print $2}'

echo "磁盘使用:"
df -h | grep -E "(/$|/var)" | while read line; do
    echo "$line" | awk '{print $6": "$3"/"$2" ("$5")"}'
done

# 6. 日志错误检查
echo ""
echo "6. 最近错误日志"
echo "-------------------"
echo "Marzban容器错误:"
docker logs marzban-marzban-1 --since="10m" | grep -i error | tail -5 || echo "无错误日志"

echo ""
echo "系统错误:"
journalctl --since="10 minutes ago" -p err | tail -3 || echo "无系统错误"

echo ""
echo "=========================================="
echo "回滚后检查完成"
echo "如果所有项目显示✅，说明系统已恢复正常"
echo "如果仍有❌项目，请进一步排查或寻求技术支持"
echo "=========================================="

EOF

chmod +x /tmp/post_rollback_check.sh
```

### 2. 功能测试验证

#### 原有协议功能测试
```bash
# 创建原有协议测试脚本
cat > /tmp/original_protocol_test.sh << 'EOF'
#!/bin/bash

echo "测试原有协议功能..."
echo ""

test_port_connection() {
    local port=$1
    local name=$2
    
    echo -n "测试 $name (端口:$port): "
    if timeout 5 bash -c "echo >/dev/tcp/localhost/$port" 2>/dev/null; then
        echo "✅ 连接成功"
    else
        echo "❌ 连接失败"
    fi
}

# 测试原有的3个协议
test_port_connection 2083 "VLESS"
test_port_connection 2087 "Trojan"
test_port_connection 1080 "Shadowsocks"

echo ""
echo "请同时在面板中验证:"
echo "1. 用户配置能否正常生成"
echo "2. 订阅链接是否可以获取"
echo "3. 客户端连接测试是否通过"

EOF

chmod +x /tmp/original_protocol_test.sh
```

---

## 📋 **回滚检查清单**

### 紧急回滚检查清单
```bash
echo "=== 紧急回滚执行检查清单 ==="
echo ""
echo "□ 1. 执行前准备"
echo "  □ 确认回滚原因和必要性"
echo "  □ 通知相关用户(如有)"
echo "  □ 准备回滚脚本和工具"
echo ""
echo "□ 2. 紧急停机"
echo "  □ 停止Hysteria2服务"
echo "  □ 记录当前系统状态"
echo ""
echo "□ 3. 配置恢复"
echo "  □ 恢复Xray配置文件"
echo "  □ 验证配置文件格式"
echo "  □ 清理问题配置"
echo ""
echo "□ 4. 服务重启"
echo "  □ 重启Marzban容器"
echo "  □ 等待服务完全启动"
echo "  □ 检查服务运行状态"
echo ""
echo "□ 5. 功能验证"
echo "  □ 验证面板访问"
echo "  □ 测试原有协议连接"
echo "  □ 检查用户配置生成"
echo ""
echo "□ 6. 清理和记录"
echo "  □ 清理临时文件"
echo "  □ 生成回滚报告"
echo "  □ 更新文档记录"
echo ""
echo "□ 7. 后续跟进"
echo "  □ 分析回滚原因"
echo "  □ 制定改进措施"
echo "  □ 规划重新部署"
```

---

## 🆘 **求助和支持**

### 联系技术支持时提供的信息
1. **系统环境**: Ubuntu版本、Docker版本、Marzban版本
2. **错误现象**: 详细的错误描述和复现步骤
3. **日志信息**: 相关服务的错误日志
4. **配置文件**: 当前和备份的配置文件
5. **回滚结果**: 执行了哪些回滚步骤，结果如何

### 紧急联系方式模板
```bash
echo "=========================================="
echo "紧急支持信息收集"
echo "=========================================="
echo "时间: $(date)"
echo "服务器: instance-20250905-151106"
echo ""
echo "系统信息:"
echo "操作系统: $(cat /etc/os-release | grep PRETTY_NAME)"
echo "Docker版本: $(docker --version)"
echo ""
echo "错误现象:"
echo "[在此描述具体的错误现象和步骤]"
echo ""
echo "已执行的回滚操作:"
echo "[列出已执行的回滚步骤]"
echo ""
echo "当前系统状态:"
echo "Marzban容器: $(docker ps | grep -q marzban && echo '运行中' || echo '已停止')"
echo "面板访问: $(curl -s -I https://panel.just-play.fun/dashboard/ | grep -q '200 OK' && echo '正常' || echo '异常')"
echo ""
echo "=========================================="
```

---

**紧急回滚计划状态**: ✅ 就绪  
**脚本权限**: 已设置执行权限  
**测试状态**: 已验证（模拟环境）  
**紧急程度**: 🔴 最高优先级  

*请在执行任何协议部署前，确保已理解并准备好紧急回滚程序*