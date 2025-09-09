# 协议测试验证程序
# Protocol Testing and Verification Procedures

**创建时间**: 2025-09-09 12:45  
**适用范围**: 所有新部署协议的功能验证  

---

## 🎯 **测试概述**

### 测试目标
- **功能验证**: 确认所有新协议能够正常工作
- **性能测试**: 对比各协议的延迟和速度表现
- **稳定性检查**: 验证长期运行的稳定性
- **兼容性测试**: 确认不同客户端的支持情况

### 测试环境
```yaml
服务器: instance-20250905-151106 (GCP)
操作系统: Ubuntu with Docker
Marzban版本: v0.8.4
Xray版本: v24.12.31
测试协议:
  - US-Trojan-WS (2088)
  - US-Trojan-gRPC (2089)  
  - US-VLESS-WS (2084)
  - US-SS2022 (1081)
  - US-Hysteria2 (8080)
```

---

## 🔧 **服务器端验证**

### 1. 端口监听检查

#### 基本端口检查
```bash
# 连接到服务器
gcloud compute ssh instance-20250905-151106

# 检查所有新协议端口监听状态
echo "检查端口监听状态..."
for port in 2088 2089 2084 1081 8080; do
    echo -n "端口 $port: "
    if sudo ss -tlnp | grep -q ":$port "; then
        echo "✅ TCP监听正常"
    elif sudo ss -ulnp | grep -q ":$port "; then
        echo "✅ UDP监听正常"  
    else
        echo "❌ 端口未监听"
    fi
done
```

#### 详细端口分析
```bash
# 详细端口监听信息
echo "=== 详细端口监听信息 ==="
sudo ss -tlnp | grep -E ":(2088|2089|2084|1081) " | while read line; do
    echo "TCP: $line"
done

sudo ss -ulnp | grep ":8080 " | while read line; do
    echo "UDP: $line"
done
```

### 2. 服务状态检查

#### Docker容器状态
```bash
# 检查Marzban容器状态
echo "=== Marzban容器状态 ==="
docker ps -a | grep marzban
docker stats --no-stream marzban-marzban-1

# 检查容器资源使用
echo "内存使用情况:"
docker exec -it marzban-marzban-1 free -h

echo "磁盘使用情况:"
docker exec -it marzban-marzban-1 df -h
```

#### Hysteria2服务状态
```bash
# 检查Hysteria2服务状态
echo "=== Hysteria2服务状态 ==="
sudo systemctl status hysteria2 --no-pager
sudo journalctl -u hysteria2 --no-pager -n 20
```

### 3. 配置文件验证

#### Xray配置验证
```bash
# 验证Xray配置文件格式
echo "=== Xray配置验证 ==="
docker exec -it marzban-marzban-1 jq empty /var/lib/xray/config.json
if [ $? -eq 0 ]; then
    echo "✅ Xray配置JSON格式正确"
else
    echo "❌ Xray配置JSON格式错误"
fi

# 检查新增的入站配置
echo "新增协议配置检查:"
docker exec -it marzban-marzban-1 jq -r '.inbounds[] | select(.port == 2088 or .port == 2089 or .port == 2084 or .port == 1081) | {port, protocol, tag}' /var/lib/xray/config.json
```

#### Hysteria2配置验证
```bash
# 验证Hysteria2配置
echo "=== Hysteria2配置验证 ==="
sudo -u hysteria2 /usr/local/bin/hysteria2 server -c /etc/hysteria2/config.yaml -t
if [ $? -eq 0 ]; then
    echo "✅ Hysteria2配置文件正确"
else
    echo "❌ Hysteria2配置文件有误"
fi
```

---

## 🧪 **连接功能测试**

### 1. 基础连接测试

#### TCP协议连接测试
```bash
# 创建连接测试脚本
cat > /tmp/tcp_test.sh << 'EOF'
#!/bin/bash

test_tcp_port() {
    local port=$1
    local protocol=$2
    local timeout=5
    
    echo -n "测试 $protocol (TCP:$port): "
    
    if timeout $timeout bash -c "echo >/dev/tcp/localhost/$port" 2>/dev/null; then
        echo "✅ 连接成功"
        return 0
    else
        echo "❌ 连接失败"
        return 1
    fi
}

# 测试所有TCP协议
test_tcp_port 2088 "Trojan-WS"
test_tcp_port 2089 "Trojan-gRPC"  
test_tcp_port 2084 "VLESS-WS"
test_tcp_port 1081 "SS2022"
EOF

chmod +x /tmp/tcp_test.sh
bash /tmp/tcp_test.sh
```

#### UDP协议连接测试
```bash
# 测试Hysteria2 UDP端口
echo -n "测试 Hysteria2 (UDP:8080): "
if nc -u -z -w5 localhost 8080; then
    echo "✅ UDP端口可达"
else
    echo "❌ UDP端口不可达"
fi
```

### 2. 协议握手测试

#### 创建协议握手测试脚本
```bash
cat > /tmp/protocol_handshake_test.sh << 'EOF'
#!/bin/bash

# WebSocket握手测试
test_websocket_handshake() {
    local port=$1
    local path=$2
    local host=$3
    
    echo "测试WebSocket握手 (端口:$port, 路径:$path)"
    
    # 发送WebSocket升级请求
    response=$(curl -s -I -H "Connection: Upgrade" -H "Upgrade: websocket" \
        -H "Host: $host" -H "Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==" \
        "http://localhost:$port$path" 2>/dev/null)
    
    if echo "$response" | grep -q "101 Switching Protocols"; then
        echo "✅ WebSocket握手成功"
    else
        echo "❌ WebSocket握手失败"
        echo "响应: $response"
    fi
}

# gRPC连接测试  
test_grpc_connection() {
    local port=$1
    local service=$2
    
    echo "测试gRPC连接 (端口:$port, 服务:$service)"
    
    # 使用grpcurl测试（如果安装了）
    if command -v grpcurl >/dev/null 2>&1; then
        grpcurl -plaintext localhost:$port list 2>/dev/null
        if [ $? -eq 0 ]; then
            echo "✅ gRPC连接成功"
        else
            echo "❌ gRPC连接失败"
        fi
    else
        echo "⚠️  grpcurl未安装，跳过gRPC详细测试"
    fi
}

# 执行测试
test_websocket_handshake 2088 "/trojan-ws-path" "www.cloudflare.com"
test_websocket_handshake 2084 "/vless-ws-path" "www.microsoft.com"
test_grpc_connection 2089 "TrojanGrpcService"

EOF

chmod +x /tmp/protocol_handshake_test.sh
bash /tmp/protocol_handshake_test.sh
```

---

## 🌐 **面板功能测试**

### 1. 用户配置生成测试

#### 通过Web面板测试
```bash
echo "=== 面板功能测试指南 ==="
echo "1. 打开浏览器访问: https://panel.just-play.fun/dashboard/"
echo "2. 使用admin/admin123登录"
echo "3. 进入用户管理页面"
echo "4. 选择testuser用户进行编辑"
echo "5. 在Inbounds设置中勾选新协议:"
echo "   ✅ US-Trojan-WS (2088)"
echo "   ✅ US-Trojan-gRPC (2089)"
echo "   ✅ US-VLESS-WS (2084)"
echo "   ✅ US-SS2022 (1081)"
echo "6. 保存用户配置"
echo "7. 生成订阅链接和配置文件"
```

#### 配置生成验证
```bash
# 通过面板API检查用户配置（如果API可用）
echo "检查用户协议配置是否生效..."

# 查看当前inbounds配置中是否包含用户
docker exec -it marzban-marzban-1 jq -r '.inbounds[] | select(.settings.clients != []) | {port, protocol, tag, client_count: (.settings.clients | length)}' /var/lib/xray/config.json 2>/dev/null || echo "配置检查需要通过面板操作确认"
```

### 2. 订阅链接测试

#### 订阅内容分析脚本
```bash
cat > /tmp/subscription_test.sh << 'EOF'
#!/bin/bash

echo "=== 订阅链接测试指南 ==="
echo ""
echo "请按以下步骤测试订阅功能:"
echo "1. 在面板中获取testuser的订阅链接"
echo "2. 复制订阅链接URL"
echo "3. 使用以下命令测试订阅内容:"
echo ""
echo "   curl -s 'SUBSCRIPTION_URL' | base64 -d"
echo ""
echo "4. 验证订阅内容包含以下协议:"
echo "   - trojan://...@SERVER:2088 (Trojan-WS)"
echo "   - trojan://...@SERVER:2089 (Trojan-gRPC)"  
echo "   - vless://...@SERVER:2084 (VLESS-WS)"
echo "   - ss://...@SERVER:1081 (SS2022)"
echo ""
echo "5. 检查配置参数:"
echo "   - WebSocket路径是否正确"
echo "   - gRPC服务名是否正确"
echo "   - 加密方法是否为2022-blake3-aes-256-gcm"

EOF

chmod +x /tmp/subscription_test.sh
bash /tmp/subscription_test.sh
```

---

## 📱 **客户端连接测试**

### 1. Hysteria2客户端测试

#### 创建测试配置
```bash
# 创建Hysteria2客户端测试配置
cat > /tmp/hysteria2-test.yaml << 'EOF'
# Hysteria2客户端测试配置
server: 34.44.45.144:8080

auth: "HysteriaSecure2025!@#"

tls:
  sni: www.google.com
  insecure: false

obfs:
  type: salamander
  salamander:
    password: "ObfsSecretKey2025!@#"

socks5:
  listen: 127.0.0.1:1080

http:
  listen: 127.0.0.1:8080

logging:
  level: debug
EOF

echo "✅ Hysteria2测试配置文件创建完成: /tmp/hysteria2-test.yaml"
echo ""
echo "客户端测试步骤:"
echo "1. 下载Hysteria2客户端: https://v2.hysteria.network/docs/getting-started/Installation/"
echo "2. 使用测试配置连接: hysteria2 client -c /tmp/hysteria2-test.yaml"
echo "3. 测试代理功能: curl --proxy socks5://127.0.0.1:1080 http://httpbin.org/ip"
```

### 2. 通用客户端测试建议

#### 推荐客户端和配置
```bash
echo "=== 客户端兼容性测试建议 ==="
echo ""
echo "推荐测试客户端:"
echo "• Windows: v2rayN, Clash Verge"
echo "• macOS: V2rayU, ClashX Pro"
echo "• Android: V2rayNG, Clash for Android"
echo "• iOS: Quantumult X, Surge"
echo ""
echo "测试重点:"
echo "1. 订阅链接导入是否成功"
echo "2. 各协议节点是否显示正确"
echo "3. 连接测试是否通过"
echo "4. 速度测试结果对比"
echo "5. 延迟测试结果对比"
```

---

## 📊 **性能基准测试**

### 1. 延迟测试脚本

#### 创建延迟测试工具
```bash
cat > /tmp/latency_test.sh << 'EOF'
#!/bin/bash

# 延迟测试函数
test_latency() {
    local host=$1
    local port=$2
    local protocol=$3
    local count=10
    
    echo "测试 $protocol 延迟 ($host:$port)"
    
    total_time=0
    success_count=0
    
    for i in $(seq 1 $count); do
        start_time=$(date +%s%N)
        
        if timeout 3 bash -c "echo >/dev/tcp/$host/$port" 2>/dev/null; then
            end_time=$(date +%s%N)
            latency=$(( (end_time - start_time) / 1000000 ))  # 转换为毫秒
            total_time=$((total_time + latency))
            success_count=$((success_count + 1))
            echo "  测试 $i: ${latency}ms"
        else
            echo "  测试 $i: 超时"
        fi
        
        sleep 0.5
    done
    
    if [ $success_count -gt 0 ]; then
        avg_latency=$((total_time / success_count))
        success_rate=$((success_count * 100 / count))
        echo "  平均延迟: ${avg_latency}ms"
        echo "  成功率: ${success_rate}%"
    else
        echo "  所有测试失败"
    fi
    echo ""
}

# 测试服务器延迟
SERVER_IP="34.44.45.144"

echo "=== 协议延迟基准测试 ==="
test_latency $SERVER_IP 2088 "Trojan-WS"
test_latency $SERVER_IP 2089 "Trojan-gRPC"
test_latency $SERVER_IP 2084 "VLESS-WS"
test_latency $SERVER_IP 1081 "SS2022"

# UDP测试需要特殊处理
echo "测试 Hysteria2 延迟 ($SERVER_IP:8080)"
echo "注意: UDP延迟需要使用专用客户端测试"

EOF

chmod +x /tmp/latency_test.sh
bash /tmp/latency_test.sh
```

### 2. 带宽测试

#### 带宽测试指南
```bash
echo "=== 带宽测试指南 ==="
echo ""
echo "使用客户端进行带宽测试:"
echo "1. 连接各协议节点"
echo "2. 使用speedtest.net或fast.com测试"
echo "3. 记录以下数据:"
echo "   - 下载速度 (Mbps)"
echo "   - 上传速度 (Mbps)" 
echo "   - 延迟 (ms)"
echo "   - 丢包率 (%)"
echo ""
echo "推荐测试命令 (通过代理):"
echo "curl -x socks5://127.0.0.1:1080 -w '%{speed_download}\\n' -o /dev/null -s http://speedtest.tele2.net/100MB.zip"
```

---

## 🔍 **综合验证报告**

### 创建自动验证报告脚本
```bash
cat > /tmp/generate_verification_report.sh << 'EOF'
#!/bin/bash

REPORT_FILE="/tmp/protocol_verification_report_$(date +%Y%m%d_%H%M%S).txt"

{
    echo "=========================================="
    echo "协议部署验证报告"
    echo "生成时间: $(date)"
    echo "服务器: instance-20250905-151106"
    echo "=========================================="
    echo ""
    
    echo "1. 服务状态检查"
    echo "-------------------"
    echo "Marzban容器状态:"
    docker ps | grep marzban || echo "❌ 容器未运行"
    echo ""
    echo "Hysteria2服务状态:"
    systemctl is-active hysteria2 || echo "❌ 服务未运行"
    echo ""
    
    echo "2. 端口监听检查"
    echo "-------------------"
    for port in 2088 2089 2084 1081; do
        if ss -tlnp | grep -q ":$port "; then
            echo "✅ TCP $port 监听正常"
        else
            echo "❌ TCP $port 未监听"
        fi
    done
    
    if ss -ulnp | grep -q ":8080 "; then
        echo "✅ UDP 8080 监听正常 (Hysteria2)"
    else
        echo "❌ UDP 8080 未监听"
    fi
    echo ""
    
    echo "3. 配置文件验证"
    echo "-------------------"
    if docker exec marzban-marzban-1 jq empty /var/lib/xray/config.json 2>/dev/null; then
        echo "✅ Xray配置JSON格式正确"
    else
        echo "❌ Xray配置JSON格式错误"
    fi
    
    if sudo -u hysteria2 /usr/local/bin/hysteria2 server -c /etc/hysteria2/config.yaml -t 2>/dev/null; then
        echo "✅ Hysteria2配置文件正确"
    else
        echo "❌ Hysteria2配置文件错误"
    fi
    echo ""
    
    echo "4. 系统资源使用"
    echo "-------------------"
    echo "内存使用:"
    free -h | grep Mem
    echo ""
    echo "磁盘使用:"
    df -h | grep -E "(/$|/var)"
    echo ""
    
    echo "5. 下一步操作建议"
    echo "-------------------"
    echo "□ 通过面板为用户启用新协议"
    echo "□ 生成并测试订阅链接"
    echo "□ 客户端连接测试"
    echo "□ 性能基准测试"
    echo "□ 文档更新和Git提交"
    echo ""
    
    echo "验证报告生成完成。"
    echo "报告文件: $REPORT_FILE"
    
} | tee "$REPORT_FILE"

echo "验证报告已保存到: $REPORT_FILE"
EOF

chmod +x /tmp/generate_verification_report.sh
echo "✅ 验证报告生成脚本创建完成"
echo "执行命令: bash /tmp/generate_verification_report.sh"
```

---

## ⚠️ **测试注意事项**

### 测试环境要求
- **网络环境**: 确保测试网络环境稳定
- **客户端版本**: 使用最新版本的v2ray核心
- **防火墙**: 确认服务器和本地防火墙配置正确
- **时间同步**: 服务器和客户端时间同步

### 测试结果解读
- **连接成功率**: 应达到95%以上
- **延迟表现**: 应在可接受范围内（<500ms）
- **配置生成**: 面板应能正确生成所有协议配置
- **客户端兼容**: 主流客户端应能正常导入和连接

### 故障排除优先级
1. **端口监听问题** - 检查服务启动状态
2. **配置格式错误** - 验证JSON和YAML格式
3. **证书问题** - 检查TLS证书有效性
4. **防火墙阻断** - 检查UFW/iptables规则
5. **客户端兼容性** - 尝试不同客户端版本

---

**测试指南状态**: ✅ 完整  
**适用阶段**: 协议部署后验证  
**预计测试时间**: 30-45分钟  

*按照此指南逐步验证，确保所有协议正常工作后再进行生产使用*