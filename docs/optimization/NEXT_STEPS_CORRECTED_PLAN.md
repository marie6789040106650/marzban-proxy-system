# 基于官方文档的节点命名优化正确方案
# Corrected Node Naming Optimization Plan Based on Official Documentation

## 📅 计划信息
- **制定日期**: 2025-09-08
- **基于发现**: Marzban官方文档深度研究
- **当前阶段**: 从错误路径转向正确实施方案
- **预期效果**: 实现节点命名从冗长到简洁的优化

---

## 🔍 官方文档关键发现

### ✅ 确认的环境变量配置
```bash
# 订阅相关环境变量 (来自官方.env.example)
SUB_PROFILE_TITLE="Subscription"           # 订阅配置标题
SUB_SUPPORT_URL="https://t.me/support"      # 支持联系地址
SUB_UPDATE_INTERVAL=12                      # 更新间隔(小时)

# 订阅URL配置
XRAY_SUBSCRIPTION_URL_PREFIX="https://example.com"  # 订阅基础URL
XRAY_SUBSCRIPTION_PATH="sub"                # 订阅路径

# 模板系统配置
CUSTOM_TEMPLATES_DIRECTORY="/var/lib/marzban/templates/"
CLASH_SUBSCRIPTION_TEMPLATE="clash/default.yml"     # Clash模板
V2RAY_SUBSCRIPTION_TEMPLATE="v2ray/default.json"    # V2Ray模板
SINGBOX_SUBSCRIPTION_TEMPLATE="singbox/default.json" # Singbox模板
SUBSCRIPTION_PAGE_TEMPLATE="subscription/index.html" # 订阅页面模板
```

### 🎯 节点命名机制解析
```yaml
官方机制说明:
  - SUB_PROFILE_TITLE: 控制客户端中显示的订阅标题
  - 节点个别命名: 可能通过订阅模板文件控制
  - 模板系统: 支持Clash、V2Ray、Singbox等不同客户端模板
  - 自定义JSON: 支持客户端特定的JSON配置定制

当前状态分析:
  - ❌ inbound tag修改确实无效 (已验证)
  - ✅ SUB_PROFILE_TITLE可能影响总体订阅标题
  - 🔍 具体节点命名需要通过模板文件修改
```

---

## 🛠️ 正确的实施方案

### 🎯 方案A: 环境变量配置 (推荐优先测试)
```bash
# Step 1: 修改环境变量
SUB_PROFILE_TITLE="US Premium"

# Step 2: 重启服务验证
sudo marzban restart

# Step 3: 验证效果
# 检查订阅标题是否变化
```

### 🎯 方案B: 订阅模板自定义 (深度定制)
```yaml
实施步骤:
  1. 创建自定义模板目录
  2. 下载并修改Clash/V2Ray模板
  3. 自定义节点命名格式
  4. 配置环境变量指向自定义模板
  5. 重启服务并验证

技术路径:
  - 研究现有模板的节点命名语法
  - 修改模板中的name/remarks字段
  - 测试不同客户端的兼容性
```

---

## 📋 详细执行计划

### 第一阶段: 环境变量测试 (立即执行)
```yaml
优先级: 🔥 最高
预计时间: 30分钟
成功概率: 70%

执行步骤:
  ✅ 1. SSH连接服务器
  ✅ 2. 备份当前.env文件
  ✅ 3. 修改SUB_PROFILE_TITLE
  ✅ 4. 重启Marzban服务
  ✅ 5. 获取新订阅并解码验证
  ✅ 6. 记录变化效果

预期结果:
  - 如果有效: 订阅标题改变，可能影响节点显示
  - 如果无效: 确认需要更深层的模板修改
```

### 第二阶段: 模板文件研究 (如果第一阶段无效)
```yaml
优先级: 🔥 高
预计时间: 1-2小时
成功概率: 85%

研究内容:
  ✅ 1. 下载当前使用的Clash模板
  ✅ 2. 分析模板中的节点命名语法
  ✅ 3. 查找name/remarks字段定义
  ✅ 4. 研究变量替换机制
  ✅ 5. 设计简洁命名方案

技术路径:
  - 分析默认模板结构
  - 找到节点名称生成逻辑
  - 设计US-Protocol格式实现
```

### 第三阶段: 自定义模板实施 (基于研究结果)
```yaml
优先级: 🔥 高
预计时间: 1小时
成功概率: 90%

实施步骤:
  ✅ 1. 创建自定义模板目录
  ✅ 2. 复制并修改现有模板
  ✅ 3. 实现简洁命名逻辑
  ✅ 4. 配置环境变量
  ✅ 5. 重启服务
  ✅ 6. 全面验证所有客户端

验证清单:
  - Clash配置导入测试
  - V2Ray客户端测试
  - 订阅解码验证
  - 多协议节点名称检查
```

---

## 🔧 具体技术实施

### 环境变量配置方法
```bash
# 1. SSH连接服务器
ssh root@34.44.45.144

# 2. 备份当前配置
sudo cp /opt/marzban/.env /opt/marzban/.env.backup.$(date +%Y%m%d)

# 3. 编辑环境变量
sudo nano /opt/marzban/.env

# 4. 添加或修改以下配置
SUB_PROFILE_TITLE="US Premium"
SUB_SUPPORT_URL=""

# 5. 重启服务
sudo marzban restart

# 6. 验证服务状态
sudo marzban status
```

### 模板自定义方法 (如果需要)
```bash
# 1. 创建模板目录
sudo mkdir -p /var/lib/marzban/templates/clash
sudo mkdir -p /var/lib/marzban/templates/v2ray

# 2. 下载并自定义模板
sudo wget -O /var/lib/marzban/templates/clash/custom.yml [模板URL]

# 3. 编辑模板节点命名部分
sudo nano /var/lib/marzban/templates/clash/custom.yml

# 4. 配置环境变量使用自定义模板
CUSTOM_TEMPLATES_DIRECTORY="/var/lib/marzban/templates/"
CLASH_SUBSCRIPTION_TEMPLATE="clash/custom.yml"
```

---

## 📊 验证和测试计划

### 验证方法
```yaml
1. 订阅解码验证:
   - 获取新的订阅链接
   - Base64解码查看节点名称
   - 对比修改前后的差异

2. 客户端导入测试:
   - Clash Verge订阅导入
   - 查看节点列表显示
   - 验证连接功能正常

3. 多协议验证:
   - 检查所有4个协议节点
   - 确认命名格式一致性
   - 验证端口和配置正确
```

### 成功标准
```yaml
理想效果:
  当前: 🚀 Marz (testuser) [VLESS - tcp]
  目标: US-Reality 或 US-VLESS

最低要求:
  - 节点名称有明显简化
  - 所有协议功能正常
  - 客户端兼容性良好

评估指标:
  ✅ 名称长度减少50%以上
  ✅ 地域标识清晰可见
  ✅ 协议类型易于识别
  ✅ 客户端显示美观
```

---

## ⚠️ 风险控制和应对

### 潜在风险
```yaml
配置风险:
  - 环境变量错误可能影响服务启动
  - 模板文件错误可能导致订阅生成失败
  - 重启服务可能造成短暂服务中断

兼容性风险:
  - 自定义命名可能影响某些客户端
  - 模板修改可能导致配置格式错误
  - 新配置可能需要用户重新导入订阅
```

### 应对措施
```yaml
操作前准备:
  ✅ 完整备份.env文件和模板文件
  ✅ 记录当前正常工作的订阅链接
  ✅ 确保有SSH访问权限和回滚能力

实施保障:
  ✅ 每次修改后立即验证服务状态
  ✅ 保持原始配置备份，支持快速回滚
  ✅ 分步骤实施，避免一次性大范围修改

验证机制:
  ✅ 修改后立即测试订阅生成
  ✅ 验证所有协议端口正常监听
  ✅ 确认客户端导入和连接功能
```

---

## 📅 执行时间安排

### 立即行动 (今天)
```yaml
第一轮测试 (30分钟):
  - 环境变量SUB_PROFILE_TITLE修改
  - 服务重启和基础验证
  - 订阅效果检查

如果第一轮有效果:
  - 继续优化其他相关变量
  - 完善配置并记录最佳实践

如果第一轮无效:
  - 立即启动模板文件研究
  - 深入分析节点命名生成机制
```

### 后续跟进 (根据结果)
```yaml
模板深度定制 (1-2小时):
  - 只有在环境变量无效时执行
  - 研究和修改订阅模板文件
  - 实现完全自定义的节点命名

最终验证和文档 (30分钟):
  - 多客户端兼容性测试
  - 效果记录和最佳实践总结
  - 更新优化方案文档
```

---

## 🎯 预期成果和价值

### 直接效果
```yaml
用户体验提升:
  🚀 Marz (testuser) [VLESS Reality - tcp] → US-Reality
  - 字符数减少: 约68%
  - 识别速度提升: 地域+协议一目了然
  - 客户端显示: 更加简洁专业

技术收益:
  ✅ 掌握Marzban环境变量配置
  ✅ 理解订阅模板自定义机制
  ✅ 建立节点命名优化标准流程
```

### 长期价值
```yaml
可扩展能力:
  - 为多地域节点部署奠定基础
  - 支持品牌化和个性化命名
  - 建立标准化的优化方法论

运维改进:
  - 简化节点识别和管理
  - 提升用户使用体验
  - 减少技术支持工作量
```

---

**执行决策**: 🚀 **立即启动第一阶段环境变量测试**  
**成功预期**: 📈 **实现节点命名显著简化，用户体验大幅提升**  
**后续规划**: 🔄 **基于实际效果决定是否进入模板深度定制阶段**

---

*此计划基于Marzban官方文档v0.8.4和实际调查结果制定，确保技术路径的正确性和可行性*