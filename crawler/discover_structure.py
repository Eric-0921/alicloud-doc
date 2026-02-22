"""
阿里云帮助文档目录结构发现脚本
使用Playwright自动抓取左侧目录树
"""

import json
import time
from playwright.sync_api import sync_playwright
from urllib.parse import urljoin, urlparse


def discover_catalog(start_url: str, output_file: str = "catalog.json"):
    """
    访问起始页面，抓取左侧目录树的完整结构
    """
    catalog = []
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, slow_mo=100)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()
        
        print(f"[INFO] 正在访问: {start_url}")
        page.goto(start_url, wait_until='networkidle', timeout=60000)
        
        # 等待页面加载完成
        time.sleep(3)
        
        # 尝试找到目录树
        print("[INFO] 正在解析目录结构...")
        
        # 尝试多种可能的选择器
        catalog_data = page.evaluate('''() => {
            const result = [];
            
            // 尝试找到目录树的根元素
            const selectors = [
                '.nav-menu',
                '.doc-nav-menu',
                '.sidebar-menu',
                '.table-of-contents',
                '.toc-tree',
                '.help-nav',
                '[class*="nav"]',
                '[class*="menu"]',
                '[class*="sidebar"]'
            ];
            
            let navElement = null;
            for (const selector of selectors) {
                const el = document.querySelector(selector);
                if (el) {
                    navElement = el;
                    console.log('Found nav with selector:', selector);
                    break;
                }
            }
            
            // 如果找不到特定选择器，尝试获取所有链接
            if (!navElement) {
                const breadcrumbs = document.querySelectorAll('.breadcrumb a, .breadcrumbs a');
                const links = document.querySelectorAll('a[href*="/help/zh/model-studio/"]');
                
                return {
                    type: 'fallback',
                    breadcrumbs: Array.from(breadcrumbs).map(a => ({
                        text: a.textContent.trim(),
                        href: a.href
                    })),
                    links: Array.from(links).slice(0, 50).map(a => ({
                        text: a.textContent.trim(),
                        href: a.href
                    }))
                };
            }
            
            return {
                type: 'tree',
                items: []
            };
        }''')
        
        print(f"[INFO] 目录类型: {catalog_data.get('type', 'unknown')}")
        
        if catalog_data.get('type') == 'fallback':
            print("[WARN] 使用备用方案获取链接")
            print(f"[INFO] 找到 {len(catalog_data.get('links', []))} 个链接")
        
        browser.close()
        
        # 保存结果
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(catalog_data, f, ensure_ascii=False, indent=2)
        
        print(f"[SUCCESS] 目录结构已保存到: {output_file}")
        return catalog_data


if __name__ == '__main__':
    START_URL = "https://www.alibabacloud.com/help/zh/model-studio/compatibility-of-openai-with-dashscope"
    discover_catalog(START_URL)
