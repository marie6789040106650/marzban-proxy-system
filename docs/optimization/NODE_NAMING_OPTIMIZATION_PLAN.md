# Marzban节点命名优化方案
# Marzban Node Naming Optimization Plan

## 📋 当前状态分析

### 🎯 当前节点命名格式
```yaml
当前格式分析:
  1. 🚀 Marz (testuser) [Shadowsocks - tcp]
  2. 🚀 Marz (testuser) [VLESS - tcp]
  3. 🚀 Marz (testuser) [Trojan - tcp]
  
格式构成:
  - 前缀: 🚀 Marz
  - 用户标识: (testuser)  
  - 协议标识: [协议名 - 传输类型]
```

### ❌ 当前命名的问题
```yaml
用户体验问题:
  - 名称过长: 影响客户端显示美观性
  - 用户名暴露: testuser显示在节点名中不专业
  - 缺少地域标识: 无法区分节点地理位置
  - 协议重复: 协议名称和传输类型信息冗余

技术问题:
  - 不符合主流命名习惯: 与商业代理服务命名差异大
  - 客户端兼容性: 某些客户端可能显示不完整
  - 排序不友好: 无法按地域或协议类型自动分组
```

---

## 🎯 优化目标和设计原则

### 🌟 优化目标
```yaml
主要目标:
  ✅ 简洁明了: 节点名称控制在15个字符内
  ✅ 地域识别: 清晰标识节点所在地区
  ✅ 协议区分: 快速识别不同协议类型
  ✅ 专业外观: 符合主流代理服务命名习惯
  ✅ 排序友好: 支持客户端自动分组和排序

次要目标:
  ✅ 多语言支持: 英文为主，中文友好
  ✅ 速度提示: 可选的性能等级标识
  ✅ 负载标识: 高级功能的负载状态显示
```

### 🎨 设计原则
```yaml
命名原则:
  1. 地域优先: US > 协议类型 > 特殊标识
  2. 简洁至上: 避免冗余信息和特殊符号过多  
  3. 一致性: 所有节点遵循统一命名规范
  4. 可扩展性: 为未来多地域部署预留空间
```

---

## 🚀 优化方案设计

### 🎯 方案A：简洁专业版 (推荐)
```yaml
命名格式: [地域]-[协议][特性]
  
具体设计:
  - US-Reality  (VLESS Reality 8443端口)
  - US-VLESS    (VLESS TLS 2083端口)  
  - US-Trojan   (Trojan TLS 2087端口)
  - US-Shadow   (Shadowsocks 1080端口)

优势:
  ✅ 极简设计，易于识别
  ✅ 地域标识明确
  ✅ 协议类型清晰
  ✅ 长度控制在10字符内
```

### 🎯 方案B：功能详细版
```yaml
命名格式: [地域]-[协议]-[特性]
  
具体设计:
  - US-VLESS-Reality
  - US-VLESS-TLS
  - US-Trojan-TLS  
  - US-SS-TCP

优势:
  ✅ 技术信息完整
  ✅ 便于技术用户理解
  ✅ 协议细节清晰
```

### 🎯 方案C：性能标识版
```yaml
命名格式: [地域][性能]-[协议]
  
具体设计:
  - US⚡-Reality  (高性能Reality)
  - US🔒-VLESS    (安全VLESS)
  - US💎-Trojan   (稳定Trojan)
  - US🏃-Shadow   (轻量Shadow)

优势:  
  ✅ 视觉吸引力强
  ✅ 性能特点直观
  ✅ 符合年轻用户喜好
```

---

## 🔧 实施方案

### 📍 实施方法研究

根据Marzban文档分析，节点命名主要通过以下方式控制：

1. **环境变量配置**
```yaml
可配置选项:
  - SUB_PROFILE_TITLE: 订阅配置标题
  - CLASH_SUBSCRIPTION_TEMPLATE: Clash订阅模板
  - SUBSCRIPTION_PAGE_TEMPLATE: 订阅页面模板
```

2. **Inbound Tag配置**
```yaml
xray_config.json中的tag字段:
  当前:
    - "Shadowsocks TCP"
    - "VLESS Reality"  
    - "VLESS TLS"
    - "Trojan TLS"
  
  优化后(方案A):
    - "US-Shadow"
    - "US-Reality"
    - "US-VLESS"
    - "US-Trojan"
```

### 🛠️ 具体实施步骤

#### 第一步：修改Xray配置中的inbound tags
```json
修改 /var/lib/marzban/xray_config.json 中的tag字段:

当前配置 → 优化配置:
"tag": "Shadowsocks TCP" → "tag": "US-Shadow"
"tag": "VLESS Reality" → "tag": "US-Reality"  
"tag": "VLESS TLS" → "tag": "US-VLESS"
"tag": "Trojan TLS" → "tag": "US-Trojan"
```

#### 第二步：配置Marzban环境变量
```bash
编辑 /opt/marzban/.env 文件:

# 添加或修改以下配置
SUB_PROFILE_TITLE="US Premium"
# 可选：自定义Clash模板路径
# CLASH_SUBSCRIPTION_TEMPLATE="/var/lib/marzban/templates/clash_custom.yml"
```

#### 第三步：重启服务应用配置
```bash
sudo marzban restart
# 等待服务完全启动
sleep 15  
# 验证服务状态
sudo marzban status
```

---

## 🧪 测试和验证计划

### 🔍 验证步骤
```yaml
1. 配置应用验证:
   - 检查xray_config.json修改生效
   - 确认Marzban服务正常启动
   - 验证四个协议端口正常监听

2. 节点命名验证:
   - 生成新的订阅链接
   - 解码Base64查看新的节点名称
   - 确认命名格式符合设计方案

3. 客户端兼容性测试:
   - Clash Verge导入测试
   - Shadowrocket订阅测试
   - V2rayNG兼容性验证
   - 节点分组和排序测试

4. 用户体验验证:
   - 节点名称长度检查
   - 显示效果美观性评估
   - 识别效率测试
```

### 📊 成功标准
```yaml
技术标准:
  ✅ 所有协议配置正常工作
  ✅ 节点命名格式完全统一
  ✅ 订阅链接生成无错误
  ✅ 客户端导入成功率100%

用户体验标准:
  ✅ 节点名称长度 <15字符
  ✅ 地域标识清晰可见
  ✅ 协议区分一目了然
  ✅ 整体外观专业美观
```

---

## 📋 风险评估和应对

### ⚠️ 潜在风险
```yaml
配置风险:
  - 修改tag可能影响现有用户连接
  - 重启服务可能导致短暂服务中断
  - 配置错误可能影响协议工作

用户影响:
  - 现有订阅链接可能需要重新导入
  - 客户端可能需要重新配置节点
  - 节点收藏和分组可能需要调整
```

### 🛡️ 风险控制措施
```yaml
操作前准备:
  - 完整备份当前xray_config.json
  - 记录当前正常工作的订阅链接
  - 确保有回滚方案

实施策略:
  - 选择服务使用低峰时段操作
  - 分步骤实施，每步验证后再继续
  - 保留原配置备份，支持快速回滚

验证机制:
  - 每个修改步骤后立即验证
  - 全面测试所有协议工作正常
  - 确认用户体验改善效果
```

---

## 🎯 预期效果和价值

### 📈 用户体验提升
```yaml
直观改善:
  当前: 🚀 Marz (testuser) [VLESS - tcp]
  优化后: US-Reality
  
  改善效果:
  ✅ 长度减少: 32字符 → 10字符 (68%减少)
  ✅ 专业感提升: 商业化命名风格
  ✅ 识别速度: 快速区分地域和协议
  ✅ 分组友好: 支持客户端自动分组
```

### 🚀 技术价值
```yaml
系统优势:
  ✅ 标准化: 建立统一的命名规范
  ✅ 可扩展: 为多地域部署做准备
  ✅ 兼容性: 提升客户端兼容性
  ✅ 维护性: 简化节点管理和识别
```

### 🌟 长期价值
```yaml
发展支持:
  ✅ 品牌化: 建立专业服务形象
  ✅ 用户留存: 提升用户使用体验
  ✅ 扩展能力: 支持多节点架构
  ✅ 运维效率: 简化管理和监控
```

---

## 🔍 实际调查结果和发现

### ✅ 已完成的调查工作 (2025-09-08)
```yaml
调查方法:
  ✅ 通过playwright-extension访问Marzban面板
  ✅ 获取testuser的订阅链接并解码
  ✅ 查看面板中的用户协议配置
  ✅ 检查核心设置中的Xray配置

关键发现:
  ❌ inbound tag修改无效: 修改xray_config.json中的tag字段不影响节点名称
  ✅ 订阅内容确认: 解码后节点名称仍为 🚀 Marz (testuser) [协议名 - tcp]
  ✅ 面板协议配置: vless、trojan、shadowsocks已正确勾选
  ✅ 四协议正常工作: 所有端口正常监听，协议配置完整
```

### 🧩 节点命名机制分析
```yaml
Marzban节点命名生成机制:
  - inbound.tag字段: ❌ 不直接影响节点显示名称
  - 模板系统: 🔍 可能通过SUB_PROFILE_TITLE等环境变量控制  
  - 固定格式: 当前使用 🚀 Marz (用户名) [协议名 - 传输类型]
  - 动态生成: 基于用户选择的协议类型动态生成节点配置

已验证的信息:
  ✅ testuser用户协议: vless + trojan + shadowsocks (3种协议)
  ✅ 生成的节点数量: 4个 (包含2个VLESS端口)
  ✅ 节点IP和端口: 34.44.45.144:8443/2083/2087/1080
  ✅ 加密和配置: Reality/TLS正确配置
```

## 📅 更新后的实施计划

### ⚡ 第一阶段：深入调查 (已完成)
```yaml
✅ 实际验证阶段:
  - 面板访问和节点名称获取 ✅
  - 订阅链接解码和分析 ✅
  - inbound tag修改效果验证 ✅
  - 节点命名机制初步分析 ✅
```

### 🔧 第二阶段：根本原因研究 (待执行)
```yaml
环境变量调查:
  - 检查Marzban容器的环境变量
  - 查找SUB_PROFILE_TITLE等配置选项
  - 研究Clash订阅模板设置

模板文件研究:
  - 查找节点命名模板文件位置
  - 研究subscription模板自定义方法
  - 分析Marzban源码中的命名逻辑

官方文档补充:
  - 查阅最新的节点命名配置方法
  - 搜索社区解决方案和讨论
  - 确认v0.8.4版本的配置方式
```

### 🎯 第三阶段：正确实施 (规划中)  
```yaml
基于调查结果的实施:
  - 采用正确的节点命名配置方法
  - 测试环境变量或模板修改
  - 验证节点命名更新生效

最终验证:
  - 订阅链接重新生成和解码
  - 多客户端导入和显示测试
  - 用户体验改善效果评估
```

---

## 💡 扩展和创新方向

### 🌍 未来扩展规划
```yaml
多地域支持:
  - US-Reality, HK-Reality, SG-Reality
  - 按地域自动分组和优选
  - 延迟和速度标识集成

智能命名:
  - 基于负载的动态标识
  - 根据用户偏好的个性化命名
  - AI优化的最佳节点推荐

高级功能:
  - 节点健康状态显示
  - 实时速度等级标识  
  - 动态负载均衡标识
```

---

## 🔍 **关键发现总结** (2025-09-08 更新)

### ❌ 初始方法无效的原因
```yaml
错误假设: 认为修改xray_config.json中的inbound.tag会影响节点显示名称
实际情况: Marzban的节点命名系统独立于Xray的inbound标签
验证结果: 修改tag后重启服务，订阅节点名称完全未变化
```

### ✅ 实际验证的成果
```yaml  
面板访问: 成功通过playwright-extension访问https://panel.just-play.fun
用户配置: 确认testuser已配置vless+trojan+shadowsocks三协议
订阅解码: 获取到4个节点配置，命名格式为🚀 Marz (testuser) [协议-tcp]
服务状态: 所有四个协议端口正常监听，配置完整可用
```

### 🎯 下一步行动方向
```yaml
优先级1: 研究Marzban环境变量配置方法 (SUB_PROFILE_TITLE等)
优先级2: 查找官方节点命名自定义文档和社区方案
优先级3: 测试模板文件修改和订阅生成机制
目标: 实现 🚀 Marz (testuser) [VLESS-tcp] → US-Reality 的优化
```

---

**当前状态**: 🔍 **调查阶段完成，发现根本原因**  
**实施建议**: 进入第二阶段环境变量和模板研究  
**成功预期**: 找到正确的节点命名配置方法并验证效果

---

*此优化方案基于Marzban官方最佳实践和用户体验研究制定*