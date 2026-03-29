# 🚀 天眼查爬虫直接运行指南

根据测试，您的环境已准备好，但需要选择适合的方案。

## 📊 测试结果

### ✅ 已确认可用的组件
1. **Python 3.14.3** - 已安装
2. **Playwright 1.58.0** - 已安装，但持久化上下文启动有问题
3. **curl_cffi 0.14.0** - 已安装，可访问天眼查 (状态码200)
4. **Chrome浏览器** - 已安装，用户数据目录存在

### ❌ 遇到的问题
- Playwright持久化上下文启动失败 (Chrome可能已在运行或被占用)
- Windows控制台编码问题 (Unicode字符显示乱码，但不影响功能)

## 🎯 推荐方案：使用curl_cffi + 手动Cookie

### 方案优势
- ✅ 无需浏览器，运行速度快
- ✅ 模拟真实浏览器指纹，减少被检测风险  
- ✅ 已测试可访问天眼查首页
- ✅ 代码简单，易于调试

### 快速开始

#### 1. 修改配置文件
编辑 `tianyancha_config.py`：
```python
# 修改为您的供应商
SUPPLIERS = [
    {"name": "华为技术有限公司", "id": "32568691"},  # 替换为实际ID
    {"name": "腾讯科技", "id": "23456789"},         # 替换为实际ID
]

# 修改输出格式
OUTPUT_FORMAT = "csv"  # 或 "json"
```

#### 2. 获取登录Cookie
**方法A：从Chrome导出Cookie（推荐）**
1. 登录天眼查 (https://www.tianyancha.com)
2. 安装Cookie编辑器扩展 (如 "EditThisCookie")
3. 导出Cookie为JSON格式
4. 保存为 `tianyancha_cookies.json`

**方法B：使用脚本自动获取**
运行以下脚本获取当前Cookie：
```bash
python get_cookies.py
```

#### 3. 运行curl_cffi爬虫
```bash
python curl_cffi_crawler.py
```

## 🔧 备用方案：修复Playwright问题

如果坚持使用Playwright，请尝试：

#### 1. 关闭所有Chrome进程
```bash
# Windows
taskkill /F /IM chrome.exe

# 或重启计算机
```

#### 2. 修改爬虫配置
编辑 `tianyancha_config.py`：
```python
HEADLESS = True  # 改为无头模式
```

#### 3. 运行修复后的爬虫
```bash
python run_crawler.py --headless
```

## 📁 已创建的文件说明

| 文件 | 用途 |
|------|------|
| `tianyancha_crawler.py` | 主爬虫脚本 (Playwright方案) |
| `tianyancha_config.py` | 配置文件 |
| `curl_cffi_crawler.py` | curl_cffi方案爬虫 |
| `run_crawler.py` | 启动脚本 |
| `test_environment.py` | 环境测试 |
| `README_TIANYANCHA.md` | 详细文档 |

## ⚡ 立即运行

### 选项1：使用curl_cffi（推荐）
```bash
# 1. 先获取cookies
python get_cookies.py

# 2. 运行爬虫  
python curl_cffi_crawler.py
```

### 选项2：使用Playwright（需修复）
```bash
# 关闭所有Chrome进程后运行
python run_crawler.py
```

## 🐛 常见问题解决

### Q1: 编码乱码问题
这是Windows控制台显示问题，不影响程序运行。可忽略或修改代码：
```python
# 在Python文件开头添加
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
```

### Q2: 被天眼查限制访问
- 增加请求延迟：`REQUEST_DELAY = (5, 15)`
- 使用代理IP
- 更换User-Agent

### Q3: 找不到公司页面
- 确保公司ID正确
- 检查是否有查看权限
- 尝试使用完整URL而非ID

### Q4: 数据提取不完整
- 更新页面选择器
- 保存页面截图分析
- 可能需要人工干预

## 📞 技术支持

如需进一步帮助：
1. 查看日志文件：`tianyancha_crawler.log`
2. 提供错误截图
3. 描述具体问题

## 🎉 下一步

1. **立即运行**：尝试curl_cffi方案
2. **测试小规模**：先爬取1-2家供应商测试
3. **逐步扩展**：确认可行后增加供应商数量
4. **优化配置**：根据结果调整请求频率等参数

---

**注意**：请遵守天眼查服务条款，合理使用爬虫，尊重网站服务器负载。