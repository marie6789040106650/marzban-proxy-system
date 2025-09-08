# 新窗口快速启动命令
# Quick Start Commands for New Window

**使用说明**: 从新窗口继续时的快速参考指令  
**更新时间**: 2025-09-08 23:07  

---

## 🚀 立即执行的关键命令

### 1. 项目环境检查
```bash
# 切换到项目目录
cd /Users/bypasser/claude-project/0908/marzban-proxy-system

# 检查git状态
git status
git branch
git log --oneline -3
```

### 2. 最关键的配置检查 🔥
```bash
# 查看实际运行的Xray配置 (最重要!)
docker exec -it marzban-marzban-1 cat /var/lib/xray/config.json

# 重点查看US-Reality部分 (端口8443)
docker exec -it marzban-marzban-1 cat /var/lib/xray/config.json | jq '.inbounds[] | select(.port == 8443)'

# 检查clients配置是否有flow参数
docker exec -it marzban-marzban-1 cat /var/lib/xray/config.json | jq '.inbounds[] | select(.port == 8443) | .settings.clients'
```

### 3. Marzban版本和支持检查
```bash
# 检查Marzban版本
docker exec -it marzban-marzban-1 marzban --version

# 搜索Reality相关配置
docker exec -it marzban-marzban-1 grep -r "xtls-rprx-vision" /code/ 2>/dev/null || echo "未找到flow参数支持"

# 查找模板文件
docker exec -it marzban-marzban-1 find /code -name "*template*" -o -name "*reality*" 2>/dev/null
```

---

## 📋 快速状态检查清单

### 当前已知信息 ✅
- 问题：US-Reality协议无连接记录
- 根因：clients中可能缺少`"flow": "xtls-rprx-vision"`参数
- 服务器：instance-20250905-151106 (GCP)
- 面板：https://panel.just-play.fun/dashboard/ (admin/admin123)
- 测试用户：testuser

### 需要立即确认 🔍
- [ ] 实际clients配置中的flow参数状态
- [ ] Marzban对Reality协议的支持程度
- [ ] 面板中Reality相关的配置选项

---

## 🎯 快速决策树

### 如果实际配置中有flow参数
```bash
# 问题可能在其他地方，继续调查：
# 1. 检查用户协议分配
# 2. 查看客户端配置
# 3. 验证端口监听状态
```

### 如果实际配置中无flow参数
```bash
# 证实了我们的分析，执行修复：
# 1. 寻找Marzban中flow参数配置位置
# 2. 修改用户模板或设置
# 3. 或考虑静态配置绕过
```

---

## 🔧 紧急修复命令 (备用)

### 静态配置测试方案
```bash
# 如果需要快速测试，可以临时添加静态用户
# 备份当前配置
docker exec -it marzban-marzban-1 cp /var/lib/xray/config.json /var/lib/xray/config.json.backup

# 修改配置添加静态测试用户 (手动编辑)
# 重启Xray测试效果
docker exec -it marzban-marzban-1 supervisorctl restart xray
```

---

## 📞 重要联系信息

### 面板访问
- **URL**: https://panel.just-play.fun/dashboard/
- **账户**: admin / admin123
- **测试用户**: testuser

### 服务器信息
- **实例**: instance-20250905-151106
- **容器**: marzban-marzban-1
- **关键端口**: 8443 (US-Reality)

---

## 📂 关键文档位置

### 必读文档
1. `docs/continuation/SESSION_CONTEXT.md` - 完整会话上下文
2. `docs/troubleshooting/US_REALITY_DIAGNOSIS_REPORT.md` - 问题诊断报告
3. `docs/planning/NEXT_STEPS_SUMMARY.md` - 行动优先级清单

### 技术参考
- `configs/xray/marzban-complete-xray-config.json` - 标准配置模板
- `docs/planning/US_REALITY_FIX_ACTION_PLAN.md` - 完整修复计划

---

## ⚡ 成功验证标准

### 修复成功的标志
```bash
# 1. 日志中应该出现
2025/09/08 XX:XX:XX from CLIENT_IP accepted tcp:TARGET [US-Reality >> DIRECT] email: 1.testuser

# 2. 配置中应该有
"clients": [
  {
    "id": "用户UUID", 
    "flow": "xtls-rprx-vision",
    "email": "1.testuser"
  }
]

# 3. 用户测试应该通过
Clash Verge中US-Reality节点连接成功
```

---

**快速启动准备**: ✅ 完成  
**下一步**: 执行第一个关键命令检查实际配置  
**预计时间**: 10-30分钟确定修复方向