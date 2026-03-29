# 天眼查风险评估技能 (Tianyancha Risk Assessment Skill)

## 概述

这是一个完整的、可重用的天眼查风险评估解决方案，封装了我们开发的混合爬虫方案。通过这个"技能"，您可以快速评估任何公司的风险状况，获取全面的风险数据。

## 核心功能

✅ **完整风险覆盖**: 自身风险、周边风险、历史风险、预警提醒  
✅ **动态内容处理**: 自动展开预警提醒获取详细表格数据  
✅ **反爬虫规避**: 混合方案有效避免天眼查反爬检测  
✅ **登录状态维持**: Cookie复用保持登录状态7天  
✅ **多种输出格式**: JSON结构化数据、HTML备份、PNG截图  
✅ **批量处理支持**: CSV文件批量评估多家公司  
✅ **风险评估报告**: 自动生成风险等级和摘要报告  

## 快速开始

### 1. 环境准备
```bash
# 安装依赖
pip install playwright drissionpage beautifulsoup4 browser-cookie3

# 安装Playwright浏览器
playwright install chromium
```

### 2. 登录状态设置
```bash
# 1. 在Chrome中登录天眼查 (必须)
# 2. 导出cookies (运行一次即可)
python -c "
import json
from browser_cookie3 import chrome
cookies = chrome(domain_name='tianyancha.com')
cookie_dict = {c.name: c.value for c in cookies}
with open('chrome_cookies.json', 'w') as f:
    json.dump(cookie_dict, f, indent=2)
print('Cookies已导出')
"
```

### 3. 使用技能

#### 方式一: 直接运行脚本
```bash
# 单个公司评估
python tianyancha_risk_assessment.py "公司名称"

# 带USCC备用搜索
python tianyancha_risk_assessment.py "公司名称" "91441900XXXXXX"

# 指定公司ID
python tianyancha_risk_assessment.py --company-id 123456789 "公司名称"

# 批量评估
python tianyancha_risk_assessment.py --batch suppliers.csv

# 仅输出Markdown报告
python tianyancha_risk_assessment.py "公司名称" --format markdown

# 调试模式 (不保存文件)
python tianyancha_risk_assessment.py "公司名称" --no-save
```

#### 方式二: 作为Python模块调用
```python
from tianyancha_risk_assessment import assess_company_risks, load_cookies

# 加载cookies
cookies = load_cookies()

# 评估公司风险
results = assess_company_risks(
    company_name="公司名称",
    company_id="123456789",  # 或使用搜索功能获取
    cookies=cookies
)

# 使用结果
print(f"风险等级: {results['risk_summary']['risk_level']}")
print(f"总风险数: {results['risk_summary']['total_risks']}")
```

#### 方式三: 在opencode中作为"伪技能"使用
当需要评估公司风险时，运行:
```bash
# 在opencode会话中 (优先名称搜索，USCC作为备选)
python tianyancha_risk_assessment.py "东莞捷荣技术股份有限公司" "91441900092030488N"
```

## 技能架构

### 混合爬虫方案
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  DrissionPage   │    │   Playwright    │    │  数据处理与输出  │
│  (ID获取阶段)   │────▶│  (风险爬取阶段)  │────▶│  (结果生成阶段)  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
        │                        │                        │
  搜索公司ID              带登录状态爬取              JSON/HTML/报告
  (优先名称搜索)         动态内容展开              风险评估摘要
  (USCC备选搜索)
```

**ID搜索策略更新**:
1. **优先**: 公司名称搜索 (用户自然使用方式)
2. **备选**: 统一社会信用代码搜索 (名称搜索失败时使用)
3. **反爬措施**: 名称搜索采用更长延迟(5-8秒)和真实请求头

### 关键组件

| 组件 | 功能 | 文件 |
|------|------|------|
| **ID搜索器** | 优先通过公司名称搜索ID，USCC作为备选 | `search_company_id_by_name()`, `search_company_id_by_uscc()` |
| **风险爬虫** | 爬取所有风险数据并展开动态内容 | `assess_company_risks()` |
| **数据解析器** | 从`__NEXT_DATA__`提取结构化数据 | `extract_risk_counts()` |
| **报告生成器** | 生成风险评估报告 | `generate_risk_report()` |
| **批量处理器** | CSV批量处理多家公司 | `batch_assessment()` |

## 输出示例

### 1. 控制台报告
```
======================================================================
天眼查风险评估报告
======================================================================
公司名称: 东莞捷荣技术股份有限公司
评估时间: 2026-03-30T02:42:14.254370
公司ID: 913909759

【风险等级评估】
风险等级: 高风险 ⚫
风险总数: 1190 条

【核心风险指标】
  自身风险: 81 条
  周边风险: 820 条
  历史风险: 93 条
  预警提醒: 196 条

【其他风险分析】
  深度风险分析: 174
  竞争风险: 18

【关键风险提示】
  ⚠️  大量预警提醒
  ⚠️  高自身风险

======================================================================
```

### 2. JSON结构化数据
```json
{
  "company_name": "东莞捷荣技术股份有限公司",
  "company_id": "913909759",
  "risk_counts": {
    "自身风险": {"count": 81, "type": 1, "list": [...]},
    "预警提醒": {"count": 196, "otherCount": 195, ...}
  },
  "risk_details": {
    "预警提醒": {
      "expanded_details": [
        {"details": "股权质押表格数据...", "expanded": true}
      ]
    }
  },
  "risk_summary": {
    "total_risks": 1190,
    "risk_level": "高风险",
    "critical_risks": ["大量预警提醒", "高自身风险"]
  }
}
```

### 3. 生成文件
```
risk_assessment_东莞捷荣技术股份有限公司_20260330_024214.json  # 完整结果
warning_detail_913909759_20260330_024210.html                 # 预警详情
自身风险_detail_913909759_20260330_024110.html                # 自身风险详情
company_page_东莞捷荣技术股份有限公司_20260330_024103.png       # 截图
```

## 风险评估标准

### 风险等级定义
| 风险总数 | 等级 | 颜色 | 建议 |
|----------|------|------|------|
| 0 | 低风险 | 🟢 | 可安全合作 |
| 1-10 | 中低风险 | 🟡 | 常规尽职调查 |
| 11-50 | 中风险 | 🟠 | 深入审查必要 |
| 51-200 | 中高风险 | 🔴 | 谨慎合作，条款约束 |
| 200+ | 高风险 | ⚫ | 避免合作或严格管控 |

### 关键风险指标
1. **预警提醒 > 10条**: 公司近期有重大变动
2. **自身风险 > 20条**: 公司自身法律合规问题严重
3. **被执行人记录**: 有未履行法律义务
4. **行政处罚**: 监管合规问题
5. **股权质押 > 30%**: 财务压力信号

## 高级用法

### 定期监控
```bash
# 每天自动监控
python -c "
from tianyancha_risk_assessment import assess_company_risks, load_cookies
import json
from datetime import datetime

cookies = load_cookies()
results = assess_company_risks('公司名称', '123456789', cookies)

# 检查风险变化
with open('previous_results.json') as f:
    previous = json.load(f)

if results['risk_summary']['total_risks'] > previous['risk_summary']['total_risks']:
    print('⚠️ 风险增加!')
"
```

### 集成到尽职调查流程
```python
def supplier_due_diligence(supplier_info):
    """供应商尽职调查"""
    from tianyancha_risk_assessment import assess_company_risks, load_cookies
    
    cookies = load_cookies()
    
    # 1. 风险评估
    risk_data = assess_company_risks(
        supplier_info['name'],
        supplier_info.get('company_id'),
        cookies
    )
    
    # 2. 风险评分
    risk_score = calculate_risk_score(risk_data)
    
    # 3. 决策建议
    if risk_score > 80:
        recommendation = "高风险，建议拒绝"
    elif risk_score > 60:
        recommendation = "中高风险，需要额外担保"
    elif risk_score > 40:
        recommendation = "中等风险，常规合作"
    else:
        recommendation = "低风险，推荐合作"
    
    return {
        'supplier': supplier_info['name'],
        'risk_score': risk_score,
        'recommendation': recommendation,
        'risk_data': risk_data
    }
```

### CSV批量处理格式
创建 `suppliers.csv`:
```csv
name,company_id,uscc,notes
东莞市益铁金属制品有限公司,519931659,9144190059213487XN,铁芯行业
东莞捷荣技术股份有限公司,913909759,91441900092030488N,注塑行业
东莞市千德手袋制品有限公司,,91441900562550119H,包装行业
```

运行批量评估:
```bash
python tianyancha_risk_assessment.py --batch suppliers.csv
```

## 故障排除

### 常见问题

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| "无法加载cookies" | cookies文件不存在或格式错误 | 重新导出cookies |
| "搜索触发反爬" | 公司名称搜索频率过高 | 使用统一社会信用代码搜索 |
| "找不到公司ID" | 公司不存在或搜索被限制 | 手动登录获取ID |
| "页面加载超时" | 网络问题或页面结构变化 | 增加`PAGE_LOAD_TIMEOUT` |
| "元素找不到" | 天眼查页面结构更新 | 更新CSS选择器 |

### 调试模式
```bash
# 启用详细日志
python tianyancha_risk_assessment.py "公司名称" --no-save

# 手动检查cookies
python -c "import json; print(json.load(open('chrome_cookies.json')).keys())"
```

### 维护检查清单
- [ ] cookies是否有效 (每月检查)
- [ ] 页面结构是否有变化 (关注CSS选择器)
- [ ] 搜索功能是否正常工作
- [ ] 输出格式是否符合需求

## 最佳实践

### 1. 使用统一社会信用代码
```bash
# ✅ 推荐: 使用USCC搜索
python tianyancha_risk_assessment.py "公司名称" "91441900XXXXXX"

# ❌ 避免: 仅使用公司名称
python tianyancha_risk_assessment.py "公司名称"
```

### 2. 合理控制频率
- **单个公司**: 每天不超过3次查询
- **批量处理**: 每家公司间隔10-20秒
- **避开高峰**: 避免工作日9-11点, 14-16点

### 3. 数据管理
```bash
# 定期清理临时文件
find . -name "*.html" -mtime +7 -delete
find . -name "*.png" -mtime +7 -delete

# 保留重要JSON结果
mkdir -p archive
mv risk_assessment_*.json archive/
```

### 4. 合规使用
- 仅用于合法商业尽职调查
- 尊重天眼查服务条款
- 保护爬取的商业数据
- 不进行恶意爬取或攻击

## 扩展开发

### 添加新的风险指标
```python
def extract_custom_risk_indicators(page):
    """提取自定义风险指标"""
    # 实现您的自定义逻辑
    pass
```

### 集成其他数据源
```python
def comprehensive_risk_assessment(company_info):
    """综合风险评估 (天眼查 + 其他来源)"""
    tianyancha_data = assess_company_risks(...)
    other_source_data = query_other_source(...)
    
    return merge_risk_data(tianyancha_data, other_source_data)
```

### 自定义报告模板
```python
from jinja2 import Template

def generate_custom_report(results, template_file):
    """使用Jinja2模板生成自定义报告"""
    with open(template_file) as f:
        template = Template(f.read())
    
    return template.render(**results)
```

## 技能更新

### 版本历史
- **v1.0** (2026-03-30): 初始版本，完整混合方案
- **v1.1** (计划): 添加代理支持，增强错误处理

### 更新检查
```bash
# 检查是否有更新
git pull origin main  # 如果有版本控制

# 重新安装依赖
pip install -r requirements.txt --upgrade
```

## 支持与反馈

### 遇到问题?
1. 检查cookies文件是否存在且有效
2. 确认Python依赖已正确安装
3. 查看控制台错误信息
4. 参考故障排除章节

### 功能建议
如需新功能或发现问题，请:
1. 记录复现步骤
2. 提供相关错误信息
3. 描述预期行为

### 技能维护
此技能设计为长期维护，定期更新以适应天眼查页面变化。

---

## 总结

这个"天眼查风险评估技能"封装了完整的技术方案，提供:

1. **可靠性**: 混合方案有效规避反爬
2. **完整性**: 覆盖所有风险类型和动态内容
3. **易用性**: 简单命令行接口和Python API
4. **扩展性**: 支持批量处理和自定义扩展
5. **维护性**: 清晰的架构和错误处理

**使用命令总结**:
```bash
# 基本使用
python tianyancha_risk_assessment.py "公司名称" "统一社会信用代码"

# 高级功能  
python tianyancha_risk_assessment.py --batch suppliers.csv --format markdown
```

**技能调用示例**:
```bash
# 在opencode中直接调用
评估供应商风险: python tianyancha_risk_assessment.py "供应商名称" "91441900XXXXXX"
```

现在您可以像使用内置技能一样，随时调用这个工具来评估任何公司的天眼查风险数据。