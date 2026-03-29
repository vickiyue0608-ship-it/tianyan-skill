# 🎭 Playwright 调用指南

本文档介绍如何在项目中调用和使用 Playwright。

## 📦 已安装的包
- `@playwright/test` - Playwright 测试框架
- `@types/node` - Node.js 类型定义
- `ts-node` - TypeScript 执行器
- `typescript` - TypeScript 编译器

## 🚀 调用方式

### 1. 作为测试框架（官方推荐）
```bash
# 运行所有测试
npm test
npx playwright test

# 交互式UI模式
npm run test:ui
npx playwright test --ui

# 仅Chrome测试
npm run test:chromium
npx playwright test --project=chromium

# 调试模式
npm run test:debug
npx playwright test --debug
```

### 2. 作为爬虫/自动化脚本
```bash
# 运行爬虫示例
npm run crawl
npx ts-node crawl-demo.ts

# 运行简单爬虫
npm run crawl:simple
npx ts-node simple-crawler.ts

# 运行截图演示
npm run screenshot
npx ts-node screenshot-demo.ts
```

### 3. 代码生成器（录制功能）
```bash
# 启动代码生成器
npm run codegen
npx playwright codegen

# 指定URL录制
npx playwright codegen https://example.com
```

### 4. 命令行工具
```bash
# 安装浏览器
npx playwright install
npx playwright install chromium

# 检查版本
npx playwright --version

# 查看帮助
npx playwright --help
npx playwright test --help
```

## 📝 代码调用示例

### 基础爬虫（TypeScript）
```typescript
import { chromium } from 'playwright';

(async () => {
  // 启动浏览器
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  
  // 访问页面
  await page.goto('https://example.com');
  
  // 获取页面信息
  const title = await page.title();
  const url = page.url();
  
  // 提取数据
  const text = await page.textContent('body');
  
  // 截图
  await page.screenshot({ path: 'example.png' });
  
  // 关闭浏览器
  await browser.close();
})();
```

### 测试用例写法
```typescript
import { test, expect } from '@playwright/test';

test('示例测试', async ({ page }) => {
  await page.goto('https://playwright.dev/');
  await expect(page).toHaveTitle(/Playwright/);
  
  await page.getByRole('link', { name: 'Get started' }).click();
  await expect(page.getByRole('heading', { name: 'Installation' })).toBeVisible();
});
```

### 元素定位方法
```typescript
// CSS选择器
await page.locator('.button').click();

// 文本定位
await page.getByText('Submit').click();

// 角色定位（推荐）
await page.getByRole('button', { name: 'Submit' }).click();

// 标签定位
await page.getByLabel('Username').fill('user');

// 占位符定位
await page.getByPlaceholder('Enter email').fill('test@example.com');

// 测试ID定位
await page.getByTestId('submit-button').click();
```

## 🔧 核心功能

### 浏览器控制
```typescript
// 启动不同浏览器
const chromiumBrowser = await chromium.launch();
const firefoxBrowser = await firefox.launch();
const webkitBrowser = await webkit.launch();

// 浏览器选项
const browser = await chromium.launch({
  headless: false,      // 显示窗口
  slowMo: 500,          // 慢动作（毫秒）
  devtools: true,       // 打开开发者工具
});

// 多上下文
const context = await browser.newContext();
const page = await context.newPage();
```

### 页面操作
```typescript
// 导航
await page.goto('https://example.com');
await page.goBack();
await page.goForward();
await page.reload();

// 等待
await page.waitForLoadState('networkidle');
await page.waitForSelector('.loaded');
await page.waitForTimeout(3000);

// 执行JavaScript
const result = await page.evaluate(() => {
  return document.title;
});
```

### 网络拦截
```typescript
// 拦截请求
await page.route('**/*.jpg', route => route.abort());

// 修改请求
await page.route('**/api/*', async route => {
  const response = await route.fetch();
  const json = await response.json();
  json.modified = true;
  await route.fulfill({ response, json });
});

// 记录请求
page.on('request', request => {
  console.log('Request:', request.url());
});
```

### 文件处理
```typescript
// 上传文件
await page.setInputFiles('input[type="file"]', 'path/to/file.jpg');

// 下载文件
const [download] = await Promise.all([
  page.waitForEvent('download'),
  page.click('a.download-link')
]);
await download.saveAs('downloaded-file.pdf');
```

## 📁 项目结构
```
D:\company risk\
├── tests/                    # 测试用例目录
│   └── example.spec.ts      # 示例测试
├── playwright.config.ts     # Playwright配置
├── package.json            # 项目配置
├── crawl-demo.ts           # 爬虫示例
├── simple-crawler.ts       # 简单爬虫
├── screenshot-demo.ts      # 截图演示
└── HOW-TO-USE.md          # 本文档
```

## 🚨 常见问题

### 1. 浏览器无法启动
```bash
# 重新安装浏览器
npx playwright install --with-deps
```

### 2. TypeScript编译错误
```bash
# 检查TypeScript配置
npx tsc --init
```

### 3. 权限问题（Windows）
```powershell
# 以管理员身份运行
Start-Process PowerShell -Verb RunAs
```

### 4. 网络超时
```typescript
// 增加超时时间
await page.goto('https://example.com', { timeout: 60000 });
```

## 📚 学习资源
- [官方文档](https://playwright.dev/docs/intro)
- [API参考](https://playwright.dev/docs/api/class-playwright)
- [TypeScript指南](https://playwright.dev/docs/test-typescript)
- [GitHub仓库](https://github.com/microsoft/playwright)

## 🎯 下一步
1. 运行 `npm test` 查看示例测试
2. 运行 `npm run crawl` 体验爬虫功能
3. 运行 `npm run codegen` 录制自动化脚本
4. 在 `tests/` 目录编写自己的测试用例