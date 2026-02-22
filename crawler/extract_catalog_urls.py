"""
抓取阿里云帮助文档左侧目录树的实际URL
通过Playwright访问网页，模拟点击目录，获取准确的URL映射
"""

import json
import time
from playwright.sync_api import sync_playwright, Page, BrowserContext

START_URL = "https://www.alibabacloud.com/help/zh/model-studio/compatibility-of-openai-with-dashscope"

def extract_menu_urls():
    """提取左侧菜单的所有URL"""
    
    menu_data = []
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=200)  # 非无头模式便于观察
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()
        
        print(f"[INFO] 正在访问: {START_URL}")
        page.goto(START_URL, wait_until='networkidle', timeout=60000)
        time.sleep(5)  # 等待页面完全加载
        
        print("[INFO] 正在分析左侧目录结构...")
        
        # 获取左侧目录的HTML结构和所有链接
        menu_info = page.evaluate('''() => {
            const results = [];
            
            // 尝试多种可能的选择器来找到左侧菜单
            const menuSelectors = [
                '#navDocument .doc-nav-menu',
                '.doc-nav ul',
                '.nav-menu',
                '[class*="nav"] ul',
                '[class*="sidebar"] ul',
                '.help-nav',
                '.table-of-contents'
            ];
            
            let menuElement = null;
            for (const selector of menuSelectors) {
                const el = document.querySelector(selector);
                if (el) {
                    // 检查是否包含多个链接
                    const links = el.querySelectorAll('a');
                    if (links.length > 5) {
                        menuElement = el;
                        console.log('Found menu with selector:', selector, 'Links:', links.length);
                        break;
                    }
                }
            }
            
            // 如果没找到，尝试获取所有可能相关的导航元素
            if (!menuElement) {
                // 获取页面中所有包含多个链接的 ul/ol 元素
                const allLists = document.querySelectorAll('ul, ol');
                for (const list of allLists) {
                    const links = list.querySelectorAll('a');
                    // 检查链接是否都指向 /help/zh/model-studio/
                    const relevantLinks = Array.from(links).filter(a => 
                        a.href && a.href.includes('/help/zh/model-studio/')
                    );
                    if (relevantLinks.length > 10) {
                        menuElement = list;
                        console.log('Found menu by link content:', relevantLinks.length);
                        break;
                    }
                }
            }
            
            if (!menuElement) {
                return { error: 'Menu not found', allLists: document.querySelectorAll('ul').length };
            }
            
            // 递归解析目录树
            function parseMenu(element, level = 0, parentPath = '') {
                const items = [];
                const children = element.children;
                
                for (const child of children) {
                    // 查找链接
                    const link = child.querySelector(':scope > a') || child.querySelector('a');
                    
                    if (link) {
                        const text = link.textContent.trim();
                        const href = link.href;
                        
                        if (text && href) {
                            const item = {
                                text: text,
                                url: href,
                                level: level,
                                path: parentPath ? parentPath + '/' + text : text
                            };
                            items.push(item);
                            
                            // 递归查找子菜单
                            const subMenu = child.querySelector('ul') || child.querySelector('ol');
                            if (subMenu) {
                                const subItems = parseMenu(subMenu, level + 1, item.path);
                                items.push(...subItems);
                            }
                        }
                    }
                }
                
                return items;
            }
            
            // 解析菜单
            const items = parseMenu(menuElement);
            
            // 同时获取页面标题和面包屑
            const breadcrumbs = Array.from(document.querySelectorAll('.breadcrumb a, .breadcrumbs a')).map(a => ({
                text: a.textContent.trim(),
                url: a.href
            }));
            
            return {
                success: true,
                menuSelector: menuElement.tagName + (menuElement.className ? '.' + menuElement.className.replace(/ /g, '.') : ''),
                totalLinks: items.length,
                items: items,
                breadcrumbs: breadcrumbs,
                pageTitle: document.title
            };
        }''')
        
        if menu_info.get('success'):
            print(f"[SUCCESS] 找到目录菜单: {menu_info.get('menuSelector')}")
            print(f"[INFO] 共 {menu_info.get('totalLinks')} 个链接")
            
            # 保存结果
            with open('extracted_menu.json', 'w', encoding='utf-8') as f:
                json.dump(menu_info, f, ensure_ascii=False, indent=2)
            
            print(f"[INFO] 结果已保存到: extracted_menu.json")
            
            # 打印前20个条目
            print("\n前20个目录项:")
            for i, item in enumerate(menu_info['items'][:20], 1):
                indent = "  " * item['level']
                print(f"{i}. {indent}{item['text']}")
                print(f"   {indent}  -> {item['url']}")
        else:
            print(f"[ERROR] 未找到目录菜单: {menu_info}")
        
        # 截图保存
        page.screenshot(path="menu_screenshot.png", full_page=True)
        print("\n[INFO] 截图已保存: menu_screenshot.png")
        
        browser.close()
        
        return menu_info


if __name__ == '__main__':
    extract_menu_urls()
