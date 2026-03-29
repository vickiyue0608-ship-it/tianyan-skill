#!/usr/bin/env python
"""
天眼查风险评估工具 (Tianyancha Risk Assessment Tool)
封装完整的爬虫方案，提供统一的公司风险评估接口

使用方法:
1. 单个公司评估: python tianyancha_risk_assessment.py "公司名称"
2. 使用统一社会信用代码: python tianyancha_risk_assessment.py "公司名称" "91441900XXXXXX"
3. 批量评估: python tianyancha_risk_assessment.py --batch suppliers.csv

依赖:
- 已登录天眼查的Chrome浏览器
- 导出的cookies文件: chrome_cookies.json
"""

import sys
import json
import time
import random
import re
import csv
import argparse
import urllib.parse
from datetime import datetime
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

# 尝试导入DrissionPage，如果失败则给出提示
try:
    from DrissionPage import SessionPage

    DRISSIONPAGE_AVAILABLE = True
except ImportError:
    DRISSIONPAGE_AVAILABLE = False
    print("警告: DrissionPage未安装，将无法自动搜索公司ID")
    print("安装: pip install DrissionPage")


def load_cookies():
    """加载并转换cookies"""
    cookies_file = "chrome_cookies.json"
    try:
        with open(cookies_file, "r", encoding="utf-8") as f:
            cookie_data = json.load(f)

        print(f"[OK] 加载cookies: {len(cookie_data)} 个键值对")

        playwright_cookies = []
        for name, value in cookie_data.items():
            cookie = {
                "name": name,
                "value": str(value),
                "domain": ".tianyancha.com",
                "path": "/",
                "expires": int(time.time() + 7 * 24 * 3600),
                "httpOnly": False,
                "secure": True,
                "sameSite": "Lax",
            }
            playwright_cookies.append(cookie)

        return playwright_cookies
    except Exception as e:
        print(f"[ERROR] 无法加载cookies: {e}")
        print("请确保已登录天眼查并导出cookies文件")
        return None


def wait_random(min_seconds=1, max_seconds=3):
    """随机等待"""
    time.sleep(random.uniform(min_seconds, max_seconds))


def search_company_id_by_name(company_name):
    """通过公司名称搜索公司ID"""
    if not DRISSIONPAGE_AVAILABLE:
        print("错误: DrissionPage未安装，无法搜索")
        return None

    print(f"搜索公司ID (公司名称: {company_name})...")

    try:
        page = SessionPage()
        # 使用URL编码的公司名称
        encoded_name = urllib.parse.quote(company_name)
        url = f"https://www.tianyancha.com/search?key={encoded_name}"

        # 设置更真实的请求头
        page.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "Cache-Control": "max-age=0",
        }

        page.get(url)
        # 名称搜索更容易触发反爬，增加等待时间
        wait_random(5, 8)

        # 检查是否被反爬
        html_content = page.html
        if "系统检测到您的操作存在异常" in html_content:
            print("警告: 搜索触发反爬机制")
            print(
                "建议: 1. 等待一段时间再试 2. 手动登录获取ID 3. 使用统一社会信用代码搜索"
            )
            return None

        # 尝试提取公司ID
        soup = BeautifulSoup(html_content, "html.parser")

        # 方法1: 从搜索结果链接中提取
        company_links = soup.find_all("a", href=re.compile(r"/company/\d+"))

        if company_links:
            # 优先选择名称完全匹配的链接
            for link in company_links:
                link_text = link.get_text(strip=True)
                if company_name in link_text:
                    href = link.get("href")
                    company_id = re.search(r"/company/(\d+)", href)
                    if company_id:
                        print(f"找到精确匹配的公司ID: {company_id.group(1)}")
                        return company_id.group(1)

            # 如果没有精确匹配，使用第一个结果
            href = company_links[0].get("href")
            company_id = re.search(r"/company/(\d+)", href)
            if company_id:
                print(f"找到公司ID (第一个结果): {company_id.group(1)}")
                return company_id.group(1)

        # 方法2: 从搜索结果中查找包含公司信息的div
        result_divs = soup.find_all(
            "div", class_=re.compile(r"search-result|company-item|result-item")
        )
        for div in result_divs:
            div_text = div.get_text(strip=True)
            if company_name in div_text:
                # 在div中查找公司链接
                links = div.find_all("a", href=re.compile(r"/company/\d+"))
                if links:
                    href = links[0].get("href")
                    company_id = re.search(r"/company/(\d+)", href)
                    if company_id:
                        print(f"从结果div中找到公司ID: {company_id.group(1)}")
                        return company_id.group(1)

        print("未找到公司ID，可能的原因:")
        print("  1. 公司名称不准确")
        print("  2. 搜索结果中没有该公司")
        print("  3. 页面结构发生变化")
        print("  4. 搜索被限制，请稍后再试")

        # 保存页面用于调试
        debug_file = f"search_debug_{company_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        with open(debug_file, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"  调试页面已保存: {debug_file}")

        return None

    except Exception as e:
        print(f"搜索失败: {e}")
        import traceback

        traceback.print_exc()
        return None


def search_company_id_by_uscc(uscc_code):
    """通过统一社会信用代码搜索公司ID"""
    if not DRISSIONPAGE_AVAILABLE:
        print("错误: DrissionPage未安装，无法搜索")
        return None

    print(f"搜索公司ID (统一社会信用代码: {uscc_code})...")

    try:
        page = SessionPage()
        url = f"https://www.tianyancha.com/search?key={uscc_code}"
        page.get(url)
        wait_random(3, 5)

        # 检查是否被反爬
        if "系统检测到您的操作存在异常" in page.html:
            print("警告: 搜索触发反爬机制")
            return None

        # 尝试提取公司ID
        # 方法1: 从搜索结果链接中提取
        html = page.html
        soup = BeautifulSoup(html, "html.parser")

        # 查找公司链接
        company_links = soup.find_all("a", href=re.compile(r"/company/\d+"))
        if company_links:
            href = company_links[0].get("href")
            company_id = re.search(r"/company/(\d+)", href)
            if company_id:
                print(f"找到公司ID: {company_id.group(1)}")
                return company_id.group(1)

        print("未找到公司ID")
        return None

    except Exception as e:
        print(f"搜索失败: {e}")
        return None


def extract_next_data_from_page(page):
    """从页面提取__NEXT_DATA__"""
    try:
        content = page.content()
        soup = BeautifulSoup(content, "html.parser")
        script_tag = soup.find("script", id="__NEXT_DATA__")
        if script_tag and script_tag.string:
            return json.loads(script_tag.string)
    except Exception as e:
        print(f"提取__NEXT_DATA__时出错: {e}")
    return None


def extract_risk_counts(next_data):
    """从__NEXT_DATA__提取风险统计"""
    risk_counts = {}
    try:
        queries = next_data["props"]["pageProps"]["dehydratedState"]["queries"]
        for query in queries:
            if "data" in query["state"] and query["state"]["data"]:
                qdata = query["state"]["data"]
                if isinstance(qdata, dict) and "data" in qdata:
                    inner_data = qdata["data"]
                    if isinstance(inner_data, dict) and "list" in inner_data:
                        risk_list = inner_data["list"]
                        for risk in risk_list:
                            name = risk.get("name", "")
                            risk_counts[name] = {
                                "count": risk.get("count", 0),
                                "type": risk.get("type", -1),
                                "list": risk.get("list", []),
                                "otherCount": risk.get("otherCount", 0),
                                "importantCount": risk.get("importantCount", 0),
                            }
    except Exception as e:
        print(f"提取风险统计时出错: {e}")
    return risk_counts


def extract_other_risk_analysis_from_page(page):
    """从页面提取其他风险分析数字"""
    other_risks = {}
    try:
        content = page.content()
        soup = BeautifulSoup(content, "html.parser")

        # 关键词列表
        keywords = [
            "深度风险分析",
            "债权/债务",
            "涉诉关系",
            "竞争风险",
            "合作风险分析",
            "经营风险提示",
        ]

        # 在整个页面中搜索关键词
        for keyword in keywords:
            elements = soup.find_all(string=re.compile(re.escape(keyword)))
            for elem in elements:
                parent = elem.parent
                for _ in range(3):
                    text = parent.get_text(strip=True)
                    numbers = re.findall(r"\d+", text)
                    if numbers:
                        other_risks[keyword] = int(numbers[0])
                        break
                    parent = parent.parent
                    if parent is None:
                        break

        # 如果没找到，设为0
        for keyword in keywords:
            if keyword not in other_risks:
                other_risks[keyword] = 0

    except Exception as e:
        print(f"提取其他风险分析时出错: {e}")

    return other_risks


def crawl_warning_detail(page, company_id):
    """爬取预警提醒详情"""
    print("  爬取预警提醒详情...")

    warning_url = f"https://www.tianyancha.com/risk/detail?watchType=1&cid={company_id}"
    page.goto(warning_url, timeout=30000, wait_until="networkidle")
    wait_random(3, 5)

    warning_items = []
    expanded_details = []

    try:
        warning_wraps = page.locator(".risk-item-warp").all()
        print(f"    找到 {len(warning_wraps)} 个预警项目容器")

        for i, wrap in enumerate(warning_wraps):
            try:
                if wrap.is_visible():
                    wrap_text = wrap.text_content().strip()

                    item_info = {
                        "index": i,
                        "text_preview": wrap_text[:200],
                        "expanded": False,
                        "details": None,
                    }

                    risk_item = wrap.locator(".risk-item").first
                    if risk_item and risk_item.is_visible():
                        item_info["has_clickable_item"] = True

                        risk_item.click()
                        wait_random(2, 3)
                        page.wait_for_timeout(2000)

                        collapse_div = wrap.locator(".riskbox-collapse").first
                        if collapse_div:
                            collapse_text = collapse_div.text_content().strip()
                            if collapse_text and len(collapse_text) > 10:
                                item_info["expanded"] = True
                                item_info["details"] = collapse_text[:1000]

                        expanded_details.append(item_info)

                    warning_items.append(wrap_text[:500])

            except Exception as e:
                print(f"    处理预警项目 {i} 时出错: {e}")
                continue

    except Exception as e:
        print(f"    爬取预警详情时出错: {e}")

    # 保存页面
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    html_file = f"warning_detail_{company_id}_{timestamp}.html"
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(page.content())

    return {
        "url": warning_url,
        "warning_items": warning_items,
        "expanded_details": expanded_details,
        "total_items": len(warning_items),
        "html_file": html_file,
    }


def crawl_risk_detail(page, risk_type, risk_type_code, company_id):
    """爬取其他风险详情"""
    print(f"  爬取{risk_type}详情...")

    risk_url = f"https://www.tianyancha.com/risk/detail?watchType={risk_type_code}&cid={company_id}"
    page.goto(risk_url, timeout=30000, wait_until="networkidle")
    wait_random(3, 5)

    content = page.content()
    soup = BeautifulSoup(content, "html.parser")

    risk_items = []

    selectors = [".risk-item", ".risk-list-item", ".risk-row", "table tbody tr"]
    for selector in selectors:
        elements = soup.select(selector)
        if elements:
            for elem in elements:
                text = elem.get_text(strip=True)
                if text and len(text) > 5:
                    risk_items.append(text[:500])

    if len(risk_items) == 0:
        paragraphs = soup.find_all("p")
        for p in paragraphs:
            text = p.get_text(strip=True)
            if text and len(text) > 20:
                risk_items.append(text[:300])

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    html_file = f"{risk_type}_detail_{company_id}_{timestamp}.html"
    with open(html_file, "w", encoding="utf-8") as f:
        f.write(content)

    return {
        "url": risk_url,
        "risk_type": risk_type,
        "risk_items": risk_items,
        "total_items": len(risk_items),
        "html_file": html_file,
    }


def assess_company_risks(company_name, company_id, cookies, save_output=True):
    """评估公司风险 - 主函数"""
    print(f"\n{'=' * 60}")
    print(f"评估公司风险: {company_name} (ID: {company_id})")
    print(f"{'=' * 60}")

    results = {
        "company_name": company_name,
        "company_id": company_id,
        "assessment_start_time": datetime.now().isoformat(),
        "risk_counts": {},
        "risk_details": {},
        "other_risk_analysis": {},
        "risk_summary": {},
        "files_generated": [],
        "screenshots": [],
    }

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
                "--no-sandbox",
            ],
        )

        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={"width": 1366, "height": 768},
        )

        if cookies:
            context.add_cookies(cookies)
            print("[OK] Cookies已添加到浏览器上下文")

        page = context.new_page()

        try:
            # 1. 访问公司页面
            print(f"\n[1/6] 访问公司页面")
            company_url = f"https://www.tianyancha.com/company/{company_id}"
            page.goto(company_url, timeout=30000, wait_until="networkidle")
            wait_random(3, 5)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_name = company_name.replace(" ", "_").replace("/", "_")
            screenshot1 = f"company_page_{safe_name}_{timestamp}.png"
            page.screenshot(path=screenshot1)
            results["screenshots"].append(screenshot1)

            # 2. 提取风险统计
            print(f"\n[2/6] 提取风险统计")
            next_data = extract_next_data_from_page(page)
            if next_data:
                risk_counts = extract_risk_counts(next_data)
                results["risk_counts"] = risk_counts

                print("  风险统计:")
                for risk_name, info in risk_counts.items():
                    print(f"    {risk_name}: {info['count']} 条")

            # 3. 提取其他风险分析
            print(f"\n[3/6] 提取其他风险分析")
            other_risks = extract_other_risk_analysis_from_page(page)
            results["other_risk_analysis"] = other_risks

            print("  其他风险分析:")
            for risk_name, count in other_risks.items():
                print(f"    {risk_name}: {count}")

            # 4. 爬取非零风险的详细内容
            print(f"\n[4/6] 爬取非零风险的详细内容")
            risk_details = {}

            risk_type_mapping = {
                "预警提醒": 1,
                "自身风险": 2,
                "周边风险": 3,
                "历史风险": 4,
            }

            for risk_name, info in risk_counts.items():
                count = info.get("count", 0)
                if count > 0:
                    print(f"  爬取 {risk_name} 详情 (共{count}条)")

                    if risk_name == "预警提醒":
                        warning_result = crawl_warning_detail(page, company_id)
                        risk_details[risk_name] = warning_result
                        results["files_generated"].append(warning_result["html_file"])
                    else:
                        risk_type_code = risk_type_mapping.get(risk_name, 2)
                        detail_result = crawl_risk_detail(
                            page, risk_name, risk_type_code, company_id
                        )
                        risk_details[risk_name] = detail_result
                        results["files_generated"].append(detail_result["html_file"])

                    wait_random(2, 4)
                else:
                    print(f"  {risk_name}: 0条，跳过详情爬取")

            results["risk_details"] = risk_details

            # 5. 生成风险评估摘要
            print(f"\n[5/6] 生成风险评估摘要")
            total_risks = sum(info.get("count", 0) for info in risk_counts.values())

            # 风险等级评估
            if total_risks == 0:
                risk_level = "低风险"
                risk_color = "🟢"
            elif total_risks < 10:
                risk_level = "中低风险"
                risk_color = "🟡"
            elif total_risks < 50:
                risk_level = "中风险"
                risk_color = "🟠"
            elif total_risks < 200:
                risk_level = "中高风险"
                risk_color = "🔴"
            else:
                risk_level = "高风险"
                risk_color = "⚫"

            # 关键风险标记
            critical_risks = []
            for risk_name, info in risk_counts.items():
                count = info.get("count", 0)
                if count > 0:
                    if risk_name == "预警提醒" and count > 10:
                        critical_risks.append("大量预警提醒")
                    elif risk_name == "自身风险" and count > 20:
                        critical_risks.append("高自身风险")
                    elif risk_name == "被执行人" in str(info):
                        critical_risks.append("被执行人记录")

            results["risk_summary"] = {
                "total_risks": total_risks,
                "risk_level": risk_level,
                "risk_color": risk_color,
                "critical_risks": critical_risks,
                "assessment_time": datetime.now().isoformat(),
            }

            # 6. 保存最终页面和截图
            print(f"\n[6/6] 保存输出文件")
            if save_output:
                final_html = page.content()
                html_file = f"comprehensive_risk_{safe_name}_{timestamp}.html"
                with open(html_file, "w", encoding="utf-8") as f:
                    f.write(final_html)
                results["files_generated"].append(html_file)

                screenshot2 = f"comprehensive_risk_{safe_name}_{timestamp}.png"
                page.screenshot(path=screenshot2)
                results["screenshots"].append(screenshot2)

        except Exception as e:
            print(f"[ERROR] 评估过程中出错: {e}")
            import traceback

            traceback.print_exc()

            # 保存错误页面
            try:
                error_html = page.content()
                error_file = f"risk_assessment_error_{company_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
                with open(error_file, "w", encoding="utf-8") as f:
                    f.write(error_html)
                results["files_generated"].append(error_file)
            except:
                pass

        finally:
            browser.close()

    results["assessment_end_time"] = datetime.now().isoformat()

    # 保存JSON结果
    if save_output:
        result_file = f"risk_assessment_{company_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(result_file, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)

        results["result_file"] = result_file
        print(f"  结果已保存: {result_file}")

    return results


def generate_risk_report(results, output_format="text"):
    """生成风险评估报告"""
    company_name = results["company_name"]
    risk_summary = results.get("risk_summary", {})
    risk_counts = results.get("risk_counts", {})
    other_risks = results.get("other_risk_analysis", {})

    if output_format == "text":
        report = f"""
{"=" * 70}
天眼查风险评估报告
{"=" * 70}
公司名称: {company_name}
评估时间: {results.get("assessment_end_time", "N/A")}
公司ID: {results.get("company_id", "N/A")}

【风险等级评估】
风险等级: {risk_summary.get("risk_level", "未知")} {risk_summary.get("risk_color", "")}
风险总数: {risk_summary.get("total_risks", 0)} 条

【核心风险指标】
"""
        for risk_name, info in risk_counts.items():
            count = info.get("count", 0)
            report += f"  {risk_name}: {count} 条\n"

        report += "\n【其他风险分析】\n"
        for risk_name, count in other_risks.items():
            if count > 0:
                report += f"  {risk_name}: {count}\n"

        critical_risks = risk_summary.get("critical_risks", [])
        if critical_risks:
            report += f"\n【关键风险提示】\n"
            for risk in critical_risks:
                report += f"  ⚠️  {risk}\n"

        report += f"\n{'=' * 70}\n"
        report += "注: 完整数据请查看JSON结果文件\n"

        return report

    elif output_format == "markdown":
        # Markdown格式报告
        report = f"""# 天眼查风险评估报告 - {company_name}

## 基本信息
- **公司**: {company_name}
- **评估时间**: {results.get("assessment_end_time", "N/A")}
- **公司ID**: {results.get("company_id", "N/A")}

## 风险等级
**{risk_summary.get("risk_level", "未知")}** {risk_summary.get("risk_color", "")}
总风险数: **{risk_summary.get("total_risks", 0)}** 条

## 风险明细

### 核心风险指标
| 风险类型 | 数量 |
|----------|------|
"""
        for risk_name, info in risk_counts.items():
            count = info.get("count", 0)
            report += f"| {risk_name} | {count} 条 |\n"

        report += "\n### 其他风险分析\n| 分析类型 | 数量 |\n|----------|------|\n"
        for risk_name, count in other_risks.items():
            if count > 0:
                report += f"| {risk_name} | {count} |\n"

        critical_risks = risk_summary.get("critical_risks", [])
        if critical_risks:
            report += "\n### ⚠️ 关键风险提示\n"
            for risk in critical_risks:
                report += f"- {risk}\n"

        report += (
            f"\n---\n*报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*"
        )

        return report


def batch_assessment(csv_file, cookies):
    """批量评估多个公司"""
    results = []

    try:
        with open(csv_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            companies = list(reader)
    except Exception as e:
        print(f"读取CSV文件失败: {e}")
        return None

    print(f"开始批量评估 {len(companies)} 家公司...")

    for i, company in enumerate(companies):
        print(f"\n[{i + 1}/{len(companies)}] 评估: {company.get('name', '未知')}")

        company_name = company.get("name", "")
        company_id = company.get("company_id", "")
        uscc_code = company.get("uscc", "")

        # 如果没有company_id，尝试搜索
        if not company_id:
            print(f"  尝试通过公司名称搜索ID: {company_name}")
            company_id = search_company_id_by_name(company_name)

            # 如果名称搜索失败但提供了USCC，尝试USCC搜索
            if not company_id and uscc_code:
                print(f"  名称搜索失败，尝试统一社会信用代码搜索: {uscc_code}")
                company_id = search_company_id_by_uscc(uscc_code)

        if not company_id:
            print(f"  跳过: 无法获取公司ID")
            continue

        # 评估风险
        try:
            risk_results = assess_company_risks(company_name, company_id, cookies)
            results.append(risk_results)

            # 生成简要报告
            report = generate_risk_report(risk_results)
            print(report)

            # 等待避免频繁请求
            if i < len(companies) - 1:
                wait_time = random.uniform(10, 20)
                print(f"  等待 {wait_time:.1f} 秒后处理下一家公司...")
                time.sleep(wait_time)

        except Exception as e:
            print(f"  评估失败: {e}")
            continue

    # 生成批量报告
    if results:
        batch_report = f"\n{'=' * 70}\n批量评估完成报告\n{'=' * 70}\n"
        batch_report += f"评估公司数: {len(results)}/{len(companies)}\n\n"

        for result in results:
            company = result["company_name"]
            risk_level = result.get("risk_summary", {}).get("risk_level", "未知")
            total_risks = result.get("risk_summary", {}).get("total_risks", 0)
            batch_report += f"- {company}: {risk_level} ({total_risks}条风险)\n"

        print(batch_report)

        # 保存批量结果
        batch_file = f"batch_assessment_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(batch_file, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)

        print(f"批量结果已保存: {batch_file}")

    return results


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="天眼查风险评估工具")
    parser.add_argument("company", nargs="?", help="公司名称")
    parser.add_argument("uscc", nargs="?", help="统一社会信用代码")
    parser.add_argument("--batch", help="批量评估CSV文件路径")
    parser.add_argument("--company-id", help="直接指定公司ID")
    parser.add_argument(
        "--format",
        choices=["text", "markdown", "json"],
        default="text",
        help="输出格式 (默认: text)",
    )
    parser.add_argument("--no-save", action="store_true", help="不保存输出文件")

    args = parser.parse_args()

    # 检查参数
    if not args.batch and not args.company:
        parser.print_help()
        print("\n示例:")
        print(
            '  单个公司 (优先名称搜索): python tianyancha_risk_assessment.py "公司名称"'
        )
        print(
            '  带USCC备用搜索: python tianyancha_risk_assessment.py "公司名称" "91441900XXXXXX"'
        )
        print("  批量处理: python tianyancha_risk_assessment.py --batch suppliers.csv")
        print(
            '  直接指定ID: python tianyancha_risk_assessment.py --company-id 123456789 "公司名称"'
        )
        print("\n搜索策略: 优先使用公司名称搜索，失败时使用统一社会信用代码搜索")
        return

    # 加载cookies
    print("加载登录状态...")
    cookies = load_cookies()
    if not cookies:
        print("错误: 无法加载cookies，请确保已登录天眼查并导出cookies")
        print(
            "运行: python -c \"import json; from browser_cookie3 import chrome; cookies = chrome(domain_name='tianyancha.com'); json.dump({c.name: c.value for c in cookies}, open('chrome_cookies.json', 'w'), indent=2)\""
        )
        return

    # 批量评估模式
    if args.batch:
        results = batch_assessment(args.batch, cookies)
        return

    # 单个公司评估模式
    company_name = args.company
    company_id = args.company_id

    # 如果没有提供company_id，尝试搜索
    if not company_id:
        print(f"尝试通过公司名称搜索ID: {company_name}")
        company_id = search_company_id_by_name(company_name)

        # 如果名称搜索失败但提供了USCC，尝试USCC搜索
        if not company_id and args.uscc:
            print(f"名称搜索失败，尝试统一社会信用代码搜索: {args.uscc}")
            company_id = search_company_id_by_uscc(args.uscc)

        # 如果两种搜索都失败
        if not company_id:
            print("警告: 无法通过搜索获取公司ID")
            print("请手动获取公司ID: 登录天眼查，搜索公司，从URL提取数字ID")
            print(f"格式: https://www.tianyancha.com/company/XXXXXXXXX")
            print("然后使用 --company-id 参数重新运行")
            return

    if not company_id:
        print("错误: 无法获取公司ID")
        print("建议:")
        print("  1. 手动登录天眼查搜索公司")
        print("  2. 从URL提取数字ID")
        print("  3. 使用 --company-id 参数指定")
        return

    # 执行风险评估
    save_output = not args.no_save
    results = assess_company_risks(company_name, company_id, cookies, save_output)

    # 生成报告
    report = generate_risk_report(results, args.format)
    print(report)

    # 如果保存了结果，显示文件信息
    if save_output and "result_file" in results:
        print(f"\n生成的文件:")
        print(f"  JSON结果: {results['result_file']}")
        if results.get("files_generated"):
            print(f"  HTML文件: {len(results['files_generated'])} 个")
        if results.get("screenshots"):
            print(f"  截图: {len(results['screenshots'])} 个")

    # 风险评估建议
    risk_level = results.get("risk_summary", {}).get("risk_level", "")
    if "高风险" in risk_level or "中高风险" in risk_level:
        print(f"\n⚠️  风险评估建议:")
        print("  - 建议进行深入尽职调查")
        print("  - 审查具体风险详情")
        print("  - 考虑风险缓解措施")
    elif "中风险" in risk_level:
        print(f"\nℹ️  风险评估建议:")
        print("  - 建议进行常规尽职调查")
        print("  - 关注风险变化趋势")
    else:
        print(f"\n✅  风险评估建议:")
        print("  - 风险水平可接受")
        print("  - 常规监控即可")


if __name__ == "__main__":
    main()
