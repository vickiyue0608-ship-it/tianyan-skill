# 天眼查供应商风险信息爬虫

使用 Playwright 自动化工具爬取天眼查供应商风险信息，支持保持已登录状态。

## 📋 功能特点

- ✅ **保持登录状态**：使用浏览器用户数据目录，无需重新登录
- ✅ **模拟真实浏览器**：避免被反爬检测
- ✅ **自动提取风险信息**：包括行政处罚、法律诉讼、失信信息等
- ✅ **多格式输出**：支持 CSV、JSON 格式
- ✅ **错误处理**：自动重试、错误日志记录
- ✅ **可视化调试**：可保存页面截图用于调试

## 🚀 快速开始

### 1. 环境准备

确保已安装：
- Python 3.10+
- Chrome 浏览器（已登录天眼查账号）

安装依赖：
```bash
pip install playwright
playwright install chromium  # 安装浏览器驱动
```

### 2. 配置爬虫

#### 2.1 修改配置文件 `tianyancha_config.py`

**重要配置项：**

1. **浏览器用户数据目录**：
   ```python
   # Windows Chrome 默认路径
   USER_DATA_DIR = r"C:\Users\你的用户名\AppData\Local\Google\Chrome\User Data"
   ```

   如何找到用户数据目录：
   - Chrome 地址栏输入 `chrome://version/`
   - 查看"个人资料路径"

2. **供应商列表**：
   ```python
   SUPPLIERS = [
       {"name": "华为技术有限公司", "url": "https://www.tianyancha.com/company/123456"},
       {"name": "腾讯科技", "id": "789012"},
   ]
   ```

   获取公司ID/URL的方法：
   - 在天眼查搜索公司
   - 复制浏览器地址栏中的公司ID
   - 示例URL: `https://www.tianyancha.com/company/32568691`

3. **爬虫行为配置**：
   ```python
   REQUEST_DELAY = (3, 8)  # 随机延迟3-8秒
   HEADLESS = False        # 调试时设为False查看浏览器操作
   OUTPUT_FORMAT = "csv"   # 输出格式
   ```

#### 2.2 创建供应商列表文件（可选）

创建 `suppliers_list.py`：
```python
# 供应商列表示例
SUPPLIERS = [
    # 格式1: 使用完整URL
    {"name": "华为技术有限公司", "url": "https://www.tianyancha.com/company/32568691"},
    
    # 格式2: 只使用公司ID
    {"name": "腾讯科技（深圳）有限公司", "id": "23456789"},
    
    # 格式3: 使用公司名称（会自动搜索）
    {"name": "阿里巴巴集团"},
    
    # 更多供应商...
]

# 在配置文件中导入
# from suppliers_list import SUPPLIERS
```

### 3. 运行爬虫

```bash
# 运行主爬虫
python tianyancha_crawler.py

# 调试模式（显示浏览器窗口）
# 修改 config.py: HEADLESS = False
```

### 4. 查看结果

爬取的数据将保存为：
- `supplier_risks.csv` - CSV格式数据
- `supplier_risks.json` - JSON格式备份
- `tianyancha_crawler.log` - 运行日志
- `screenshots/` - 页面截图（如启用）

## 🔧 高级配置

### 自定义提取规则

在 `tianyancha_config.py` 中修改 `EXTRACTION_RULES`：

```python
EXTRACTION_RULES = {
    "经营风险": {
        "container": "//div[contains(@class, 'penalty-list')]",
        "fields": {
            "处罚类型": ".type",
            "处罚金额": ".amount",
            "处罚日期": ".date",
        }
    }
}
```

### 使用代理

```python
PROXY = {
    "server": "http://127.0.0.1:8080",
    "username": "user",  # 可选
    "password": "pass",  # 可选
}
```

### 修改选择器

如果天眼查页面结构变化，更新 `SELECTORS`：

```python
SELECTORS = {
    "risk_tab": "//a[contains(@href, 'risk')]",
    "risk_items": ".risk-table tbody tr",
}
```

## 🐛 常见问题

### Q1: 提示"未检测到登录状态"
- 确保 Chrome 已登录天眼查账号
- 检查 `USER_DATA_DIR` 路径是否正确
- 尝试手动访问天眼查确认登录状态

### Q2: 找不到公司页面
- 检查公司ID/URL是否正确
- 确保有查看该公司信息的权限
- 尝试使用完整的公司名称

### Q3: 爬取速度太慢
- 适当减小 `REQUEST_DELAY` 值
- 检查网络连接
- 考虑使用代理IP

### Q4: 被反爬限制
- 增加 `REQUEST_DELAY` 随机延迟
- 启用代理轮换
- 减少单次爬取数量
- 使用 `HEADLESS = False` 避免被检测

### Q5: 数据提取不完整
- 检查页面截图确认页面结构
- 更新 `SELECTORS` 配置
- 可能需要手动编写提取逻辑

## 📊 输出数据格式

### CSV 格式示例：
```csv
company_name,company_url,crawl_time,行政处罚_keyword_count,行政处罚_mentions,...
华为技术有限公司,https://...,2024-01-01,3,"['行政处罚', '罚款']",...
```

### JSON 格式示例：
```json
[
  {
    "company_name": "华为技术有限公司",
    "company_url": "https://www.tianyancha.com/company/32568691",
    "crawl_time": "2024-01-01T10:00:00",
    "risk_info": {
      "行政处罚": {
        "keyword_count": 3,
        "mentions": ["行政处罚", "罚款"]
      }
    }
  }
]
```

## 🔄 更新与维护

### 更新 Playwright
```bash
pip install --upgrade playwright
playwright install --force
```

### 查看日志
```bash
# 查看实时日志
tail -f tianyancha_crawler.log

# 查看错误信息
grep ERROR tianyancha_crawler.log
```

## ⚠️ 注意事项

1. **合法使用**：遵守天眼查服务条款，仅用于合法用途
2. **频率限制**：避免高频请求，尊重网站服务器
3. **数据用途**：爬取的数据仅供内部参考，不得用于商业用途
4. **账号安全**：使用专用账号，避免使用个人主账号

## 📞 技术支持

遇到问题请检查：
1. 查看日志文件 `tianyancha_crawler.log`
2. 查看截图目录 `screenshots/`
3. 确保 Chrome 和 Playwright 版本兼容

如需帮助，请提供：
- 错误日志
- 相关截图
- 配置文件（敏感信息请脱敏）

## 📚 相关资源

- [Playwright 官方文档](https://playwright.dev/python/)
- [天眼查官方网站](https://www.tianyancha.com)
- [Python 爬虫最佳实践](https://docs.python.org/3/howto/webscraping.html)

---

**免责声明**：本工具仅用于技术学习和研究，使用者应遵守相关法律法规和网站规定，对使用本工具造成的任何后果不承担责任。