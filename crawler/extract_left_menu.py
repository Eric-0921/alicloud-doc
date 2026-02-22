"""
专门抓取左侧文档目录树
"""

import json
import time
from playwright.sync_api import sync_playwright

START_URL = "https://www.alibabacloud.com/help/zh/model-studio/compatibility-of-openai-with-dashscope"

def extract_left_menu():
    """提取左侧文档目录"""
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, slow_mo=100)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()
        
        print(f"[INFO] 正在访问: {START_URL}")
        page.goto(START_URL, wait_until='networkidle', timeout=60000)
        time.sleep(5)
        
        print("[INFO] 正在分析左侧目录结构...")
        
        # 获取页面所有带链接的元素并分析
        menu_info = page.evaluate('''() => {
            // 获取页面中所有链接
            const allLinks = document.querySelectorAll('a');
            const urlMap = new Map();
            
            for (const link of allLinks) {
                const href = link.href;
                const text = link.textContent.trim();
                
                // 筛选目标链接
                if (href && href.includes('/help/zh/model-studio/') && 
                    text && text.length > 0 && text.length < 100 &&
                    !href.includes('#') && !href.includes('?spm=')) {
                    
                    // 去重
                    if (!urlMap.has(href)) {
                        urlMap.set(href, {
                            text: text,
                            url: href
                        });
                    }
                }
            }
            
            // 转换为数组并排序
            const items = Array.from(urlMap.values());
            
            // 尝试找到层级关系
            // 获取所有列表项
            const listItems = [];
            const uls = document.querySelectorAll('ul');
            
            for (const ul of uls) {
                const lis = ul.querySelectorAll(':scope > li');
                if (lis.length >= 5) {
                    const parentText = ul.closest('li')?.querySelector('a')?.textContent?.trim() || '';
                    for (const li of lis) {
                        const a = li.querySelector('a');
                        if (a) {
                            listItems.push({
                                text: a.textContent.trim(),
                                url: a.href,
                                parent: parentText
                            });
                        }
                    }
                }
            }
            
            return {
                totalLinks: items.length,
                links: items.slice(0, 100),  // 取前100个
                listItems: listItems.slice(0, 100)
            };
        }''')
        
        print(f"[INFO] 找到 {menu_info['totalLinks']} 个相关链接")
        print(f"[INFO] 找到 {len(menu_info['listItems'])} 个列表项")
        
        # 保存结果
        with open('left_menu_links.json', 'w', encoding='utf-8') as f:
            json.dump(menu_info, f, ensure_ascii=False, indent=2)
        
        print(f"[SUCCESS] 结果已保存到: left_menu_links.json")
        
        # 打印前50个
        print("\n前50个链接:")
        for i, item in enumerate(menu_info['links'][:50], 1):
            print(f"{i}. {item['text']}")
            print(f"   -> {item['url']}")
        
        browser.close()


if __name__ == '__main__':
    extract_left_menu()
