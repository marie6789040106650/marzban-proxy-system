# Reality停用 + 替代协议部署执行检查清单
# Reality Shutdown + Alternative Protocols Deployment Execution Checklist

**创建时间**: 2025-09-09 13:15  
**执行状态**: 🟡 准备执行  
**检查人**: _______________  
**执行时间**: _______________  

---

## 📋 **执行前准备检查清单**

### ☐ 环境确认
- [ ] **服务器连接正常**: `gcloud compute ssh instance-20250905-151106`
- [ ] **面板访问正常**: https://panel.just-play.fun/dashboard/
- [ ] **当前协议状态确认**: 3/4协议正常工作
- [ ] **系统资源充足**: 内存<80%, 磁盘<80%
- [ ] **备份计划就绪**: 紧急回滚脚本已准备

### ☐ 权限和工具检查
- [ ] **SSH连接权限**: 能够执行sudo命令
- [ ] **Docker权限**: 能够操作marzban容器
- [ ] **面板管理权限**: admin/admin123登录正常
- [ ] **必要工具安装**: jq, curl, netstat可用
- [ ] **文档资料就绪**: 所有执行文档已创建

---

## 🚫 **阶段一：Reality协议安全停用**

### ☐ 步骤1.1: 备份当前配置 (5分钟)
- [ ] **创建带时间戳备份**:
  ```bash
  docker exec -it marzban-marzban-1 cp /var/lib/xray/config.json /var/lib/xray/config.json.$(date +%Y%m%d_%H%M%S).backup
  ```
- [ ] **验证备份文件存在**:
  ```bash
  docker exec -it marzban-marzban-1 ls -la /var/lib/xray/config.json*
  ```
- [ ] **验证JSON格式正确**:
  ```bash  
  docker exec -it marzban-marzban-1 jq empty /var/lib/xray/config.json
  ```
- [ ] **记录备份文件名**: ___________________________

### ☐ 步骤1.2: 关闭Reality协议 (5分钟)
- [ ] **访问面板Core Settings**
- [ ] **定位8443端口Reality配置**  
- [ ] **删除Reality入站配置段**
- [ ] **保存配置更改**
- [ ] **验证配置已保存**

### ☐ 步骤1.3: 清理用户Reality配置 (3分钟)
- [ ] **进入用户管理页面**
- [ ] **编辑testuser用户**:
  - [ ] 取消勾选US-Reality协议
  - [ ] 保存用户配置
- [ ] **编辑realitytest用户**:
  - [ ] 取消勾选US-Reality协议  
  - [ ] 保存用户配置
- [ ] **确认用户配置更新成功**

### ☐ 步骤1.4: 验证系统稳定性 (2分钟)
- [ ] **重启Marzban服务**:
  ```bash
  docker restart marzban-marzban-1
  ```
- [ ] **等待服务启动** (30秒)
- [ ] **验证其他协议正常**:
  ```bash
  docker exec -it marzban-marzban-1 netstat -tlnp | grep -E ":(2083|2087|1080) "
  ```
- [ ] **检查面板访问**: `curl -I https://panel.just-play.fun/dashboard/`
- [ ] **确认Reality端口不再监听**

**阶段一完成时间**: _______________  
**阶段一状态**: □ 成功 □ 失败 (原因:_____________)

---

## ➕ **阶段二：新增协议部署**

### ☐ 步骤2.1: Trojan + WebSocket (2088) (15分钟)
- [ ] **访问面板Core Settings**
- [ ] **添加新的Inbound配置**
- [ ] **粘贴Trojan-WS JSON配置**:
  ```json
  {
    "port": 2088,
    "protocol": "trojan",
    "settings": {"clients": []},
    "streamSettings": {
      "network": "ws",
      "security": "tls",
      "tlsSettings": {
        "serverName": "www.cloudflare.com",
        "certificates": [{
          "certificateFile": "/var/lib/marzban/certs/fullchain.pem",
          "keyFile": "/var/lib/marzban/certs/privkey.pem"
        }]
      },
      "wsSettings": {
        "path": "/trojan-ws-path",
        "headers": {"Host": "www.cloudflare.com"}
      }
    },
    "tag": "US-Trojan-WS"
  }
  ```
- [ ] **保存配置**
- [ ] **验证端口监听**: `ss -tlnp | grep :2088`
- [ ] **记录部署状态**: □ 成功 □ 失败

### ☐ 步骤2.2: Trojan + gRPC (2089) (15分钟)
- [ ] **添加Trojan-gRPC配置**
- [ ] **粘贴完整JSON配置** (详见PROTOCOL_CONFIGURATION_GUIDE.md)
- [ ] **保存配置**
- [ ] **验证端口监听**: `ss -tlnp | grep :2089`
- [ ] **记录部署状态**: □ 成功 □ 失败

### ☐ 步骤2.3: VLESS + WebSocket (2084) (15分钟)
- [ ] **添加VLESS-WS配置**
- [ ] **粘贴完整JSON配置**
- [ ] **保存配置**
- [ ] **验证端口监听**: `ss -tlnp | grep :2084`
- [ ] **记录部署状态**: □ 成功 □ 失败

### ☐ 步骤2.4: Shadowsocks 2022 (1081) (15分钟)
- [ ] **生成SS2022密码**:
  ```bash
  docker exec -it marzban-marzban-1 openssl rand -base64 32
  ```
- [ ] **记录生成的密码**: ___________________________
- [ ] **添加SS2022配置** (使用生成的密码)
- [ ] **保存配置**
- [ ] **验证端口监听**: `ss -tlnp | grep :1081`
- [ ] **记录部署状态**: □ 成功 □ 失败

**阶段二完成时间**: _______________  
**阶段二状态**: □ 全部成功 □ 部分成功 □ 全部失败

---

## 🌟 **阶段三：Hysteria2独立部署**

### ☐ 步骤3.1: 环境准备 (10分钟)
- [ ] **创建hysteria2用户**:
  ```bash
  sudo useradd -r -s /bin/false hysteria2
  ```
- [ ] **验证用户创建**: `id hysteria2`
- [ ] **检查端口8080未被占用**: `ss -ulnp | grep :8080`
- [ ] **创建必要目录**:
  ```bash
  sudo mkdir -p /etc/hysteria2 /var/log/hysteria2
  sudo chown hysteria2:hysteria2 /etc/hysteria2 /var/log/hysteria2
  ```

### ☐ 步骤3.2: 软件安装 (10分钟)
- [ ] **下载Hysteria2二进制**:
  ```bash
  sudo wget https://download.hysteria.network/app/latest/hysteria-linux-amd64 -O /usr/local/bin/hysteria2
  ```
- [ ] **设置执行权限**: `sudo chmod +x /usr/local/bin/hysteria2`
- [ ] **验证安装**: `/usr/local/bin/hysteria2 version`
- [ ] **记录版本信息**: ___________________________

### ☐ 步骤3.3: 配置文件创建 (15分钟)
- [ ] **创建主配置文件** `/etc/hysteria2/config.yaml`
- [ ] **复制完整配置** (详见HYSTERIA2_DEPLOYMENT_GUIDE.md)
- [ ] **设置文件权限**:
  ```bash
  sudo chown hysteria2:hysteria2 /etc/hysteria2/config.yaml
  sudo chmod 600 /etc/hysteria2/config.yaml
  ```
- [ ] **验证配置格式**:
  ```bash
  sudo -u hysteria2 /usr/local/bin/hysteria2 server -c /etc/hysteria2/config.yaml -t
  ```

### ☐ 步骤3.4: 系统服务配置 (10分钟)
- [ ] **创建systemd服务文件** `/etc/systemd/system/hysteria2.service`
- [ ] **重新加载systemd**: `sudo systemctl daemon-reload`
- [ ] **启用服务**: `sudo systemctl enable hysteria2`
- [ ] **启动服务**: `sudo systemctl start hysteria2`
- [ ] **验证服务状态**: `sudo systemctl status hysteria2`
- [ ] **检查端口监听**: `sudo ss -ulnp | grep :8080`

**阶段三完成时间**: _______________  
**阶段三状态**: □ 成功 □ 失败 (原因:_____________)

---

## 🧪 **阶段四：功能验证测试**

### ☐ 步骤4.1: 服务器端验证 (10分钟)
- [ ] **端口监听检查**:
  ```bash
  for port in 2088 2089 2084 1081; do
    echo "TCP $port: $(ss -tlnp | grep -q ":$port " && echo "✅" || echo "❌")"
  done
  echo "UDP 8080: $(ss -ulnp | grep -q ":8080 " && echo "✅" || echo "❌")"
  ```
- [ ] **服务状态检查**:
  - [ ] Marzban容器: `docker ps | grep marzban`
  - [ ] Hysteria2服务: `systemctl is-active hysteria2`
- [ ] **配置文件验证**:
  ```bash
  docker exec -it marzban-marzban-1 jq empty /var/lib/xray/config.json
  ```
- [ ] **记录验证结果**: ___________________________

### ☐ 步骤4.2: 面板功能测试 (10分钟)
- [ ] **访问面板**: https://panel.just-play.fun/dashboard/
- [ ] **编辑testuser用户**
- [ ] **启用所有新协议**:
  - [ ] US-Trojan-WS (2088)
  - [ ] US-Trojan-gRPC (2089)  
  - [ ] US-VLESS-WS (2084)
  - [ ] US-SS2022 (1081)
- [ ] **保存用户配置**
- [ ] **生成订阅链接**: □ 成功 □ 失败
- [ ] **下载配置文件**: □ 成功 □ 失败

### ☐ 步骤4.3: 连接测试 (10分钟)
- [ ] **TCP端口连通性**:
  ```bash
  for port in 2088 2089 2084 1081; do
    timeout 5 bash -c "echo >/dev/tcp/localhost/$port" && echo "Port $port: OK" || echo "Port $port: FAIL"
  done
  ```
- [ ] **UDP端口连通性**: `nc -u -z -w5 localhost 8080`
- [ ] **记录测试结果**: ___________________________

**阶段四完成时间**: _______________  
**阶段四状态**: □ 全部通过 □ 部分通过 □ 未通过

---

## 📚 **阶段五：文档和Git记录**

### ☐ 步骤5.1: 客户端配置生成 (10分钟)
- [ ] **复制Hysteria2客户端配置**: `HYSTERIA2_CLIENT_CONFIG.yaml`
- [ ] **更新服务器IP地址**: 将34.44.45.144替换为实际IP
- [ ] **验证配置文件完整性**
- [ ] **创建客户端使用说明**

### ☐ 步骤5.2: 执行报告生成 (10分钟)
- [ ] **运行验证报告脚本**: `bash /tmp/generate_verification_report.sh`
- [ ] **记录最终协议状态**:
  ```
  ✅ US-VLESS (2083): ___________
  ✅ US-Trojan (2087): ___________
  ✅ US-Shadow (1080): ___________
  ➕ US-Trojan-WS (2088): ___________
  ➕ US-Trojan-gRPC (2089): ___________
  ➕ US-VLESS-WS (2084): ___________
  ➕ US-SS2022 (1081): ___________
  ➕ US-Hysteria2 (8080): ___________
  ❌ US-Reality (8443): 已停用
  ```
- [ ] **总协议数**: ___/7 正常工作
- [ ] **成功率**: ___%

### ☐ 步骤5.3: Git版本控制 (10分钟)
- [ ] **切换到项目目录**:
  ```bash
  cd /Users/bypasser/claude-project/0908/marzban-proxy-system
  ```
- [ ] **添加所有新文档**:
  ```bash
  git add docs/execution/*.md
  git add REALITY_SHUTDOWN_EXECUTION_PLAN.md
  git add HYSTERIA2_CLIENT_CONFIG.yaml
  git add EXECUTION_CHECKLIST.md
  ```
- [ ] **提交变更**:
  ```bash
  git commit -m "停用Reality协议 + 部署5种替代协议方案

  - 停用US-Reality(8443)避免GFW识别风险
  - 新增Trojan+WebSocket(2088)抗DPI检测
  - 新增Trojan+gRPC(2089)高并发HTTP/2伪装
  - 新增VLESS+WebSocket(2084)轻量级传输
  - 新增Shadowsocks2022(1081)现代AEAD加密  
  - 独立部署Hysteria2(8080)QUIC高性能协议
  - 创建完整执行文档和操作手册

  协议矩阵: 3/4 → 7/7 全部可用"
  ```
- [ ] **推送到远程** (如果配置了): `git push origin main`

**阶段五完成时间**: _______________  
**阶段五状态**: □ 成功 □ 失败

---

## 📊 **最终验收标准**

### ☐ 必须满足条件 (全部√才能验收)
- [ ] **Reality协议已完全停用** - 8443端口不再监听
- [ ] **4种新协议全部部署成功** - 2088/2089/2084/1081端口监听正常
- [ ] **Hysteria2独立服务运行正常** - 8080 UDP端口监听正常
- [ ] **面板功能完全正常** - 能够生成用户配置和订阅链接  
- [ ] **原有协议保持正常** - 2083/2087/1080协议不受影响
- [ ] **系统资源使用正常** - 内存和CPU使用率在合理范围
- [ ] **紧急回滚方案就绪** - 回滚脚本测试可用

### ☐ 性能指标验证
- [ ] **协议总数**: 7个可用协议 (目标达成)
- [ ] **协议成功率**: ≥90% (7/7或6/7)
- [ ] **系统内存使用**: <80%
- [ ] **服务响应时间**: 面板访问<3秒
- [ ] **端口连通率**: 100%

### ☐ 文档完整性检查
- [ ] **执行计划文档**: REALITY_SHUTDOWN_EXECUTION_PLAN.md
- [ ] **协议配置指南**: PROTOCOL_CONFIGURATION_GUIDE.md  
- [ ] **Hysteria2部署指南**: HYSTERIA2_DEPLOYMENT_GUIDE.md
- [ ] **测试验证程序**: TESTING_VERIFICATION_PROCEDURES.md
- [ ] **紧急回滚计划**: ROLLBACK_EMERGENCY_PLAN.md
- [ ] **客户端配置**: HYSTERIA2_CLIENT_CONFIG.yaml
- [ ] **执行检查清单**: EXECUTION_CHECKLIST.md (本文件)

---

## ⚠️ **异常处理记录**

### 遇到的问题和解决方案
```
问题1: _________________________________________________
解决: _________________________________________________
时间: _________________________________________________

问题2: _________________________________________________
解决: _________________________________________________
时间: _________________________________________________

问题3: _________________________________________________
解决: _________________________________________________  
时间: _________________________________________________
```

### 回滚执行记录 (如需要)
- [ ] **回滚原因**: _________________________________
- [ ] **回滚时间**: _________________________________
- [ ] **回滚方法**: _________________________________
- [ ] **回滚结果**: _________________________________

---

## ✅ **执行完成确认**

### 执行人员签名
- **主执行人**: _______________    **时间**: _______________
- **验证人**: _______________      **时间**: _______________

### 最终状态确认
- **项目状态**: □ 完全成功 □ 部分成功 □ 失败
- **协议工作数量**: ___/7
- **是否需要后续跟进**: □ 是 □ 否
- **后续工作计划**: _________________________________

### 用户通知
- [ ] **通知相关用户新协议可用**
- [ ] **分发新的客户端配置文件**
- [ ] **更新使用文档和教程**

---

**检查清单版本**: v1.0  
**适用项目**: Marzban代理系统协议优化  
**最后更新**: 2025-09-09 13:15  

*按照此检查清单逐项执行，确保部署过程的完整性和可靠性*