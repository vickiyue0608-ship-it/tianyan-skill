"""
天眼查爬虫配置文件
请根据实际情况修改配置
"""

# ==================== 浏览器配置 ====================
# 方法1: 使用已登录的浏览器用户数据目录 (推荐)
# Chrome 用户数据目录通常位于:
# Windows: C:\\Users\\<用户名>\\AppData\\Local\\Google\\Chrome\\User Data
# macOS: ~/Library/Application Support/Google/Chrome
# Linux: ~/.config/google-chrome
USER_DATA_DIR = r"C:\Users\yueqi\AppData\Local\Google\Chrome\User Data"

# 方法2: 使用cookies文件 (如果已导出cookies)
COOKIES_FILE = None  # 例如: "tianyancha_cookies.json"

# 浏览器类型: "chromium", "chrome", "msedge", "firefox", "webkit"
BROWSER_TYPE = "chrome"  # 使用Chrome浏览器

# ==================== 爬虫配置 ====================
# 要爬取的供应商列表 (公司名称或天眼查ID)
SUPPLIERS = [
    # 从供应商清单.csv导入的三家公司
    {
        "name": "东莞市益铁金属制品有限公司",
        "company_id": "519931659",  # 从天眼查获取的公司ID
        "note": "统一社会信用代码: 9144190059213487XN, 行业: 铁芯",
    },
    {
        "name": "东莞捷荣技术股份有限公司",
        "company_id": "913909759",  # 从多策略搜索获取的有效ID
        "note": "统一社会信用代码: 91441900092030488N, 行业: 注塑, 上市: 是",
    },
    {
        "name": "东莞市千德手袋制品有限公司",
        "company_id": "177476839469",  # 从搜索页面提取的ID（需验证）
        "note": "统一社会信用代码: 91441900562550119H, 行业: 包装",
    },
]

# 爬取的风险信息类型
RISK_INFO_TYPES = [
    "经营风险",  # 包括行政处罚、诉讼等
    "司法风险",  # 法律诉讼
    "监管风险",  # 监管处罚
    "信用风险",  # 失信信息
    "知识产权风险",  # 专利、商标纠纷
]

# ==================== 爬虫行为配置 ====================
# 请求间隔 (秒)，避免被封
REQUEST_DELAY = (10, 20)  # 随机延迟范围，避免429错误

# 超时设置 (秒)
PAGE_LOAD_TIMEOUT = 30
ACTION_TIMEOUT = 10

# 是否启用无头模式 (True: 不显示浏览器窗口，False: 显示窗口)
HEADLESS = False  # 建议调试时设为False，查看浏览器操作

# 是否保存截图 (用于调试)
SAVE_SCREENSHOTS = True
SCREENSHOT_DIR = "screenshots"

# 输出配置
OUTPUT_FORMAT = "csv"  # "csv", "json", "excel"
OUTPUT_FILE = "supplier_risks.csv"

# ==================== 代理配置 ====================
# 如果需要代理，请配置
PROXY = None
# PROXY = {
#     "server": "http://127.0.0.1:8080",
#     "username": "user",  # 可选
#     "password": "pass",  # 可选
# }

# ==================== 高级配置 ====================
# 页面等待选择器配置
SELECTORS = {
    # 登录后页面验证元素
    "logged_in_indicator": ".user-name, .nav-user, .login-success",
    # 风险信息标签页
    "risk_tab": "//div[contains(@class, 'nav-tabs')]//a[contains(text(), '风险')]",
    # 风险信息容器
    "risk_container": ".risk-info, .risk-list, .company-risk",
    # 分页控件
    "pagination": ".pagination, .ant-pagination",
    "next_page": ".next, .ant-pagination-next",
    # 具体风险项
    "risk_items": ".risk-item, .risk-row, table tbody tr",
}

# 自定义提取规则 (根据需要添加)
EXTRACTION_RULES = {
    # 示例: 经营风险提取
    "business_risk": {
        "container": "//div[contains(@class, 'business-risk')]",
        "fields": {
            "处罚类型": ".penalty-type",
            "处罚内容": ".penalty-content",
            "处罚金额": ".penalty-amount",
            "处罚日期": ".penalty-date",
            "处罚机关": ".penalty-org",
        },
    }
}
