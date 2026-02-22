"""
分析页面结构，找出目录树的位置
"""

import json
import time
from playwright.sync_api import sync_playwright


def analyze_page(url: str):
    """分析页面HTML结构"""
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()
        
        print(f"[INFO] 正在访问: {url}")
        page.goto(url, wait_until='networkidle', timeout=60000)
        time.sleep(3)
        
        # 获取页面标题
        title = page.title()
        print(f"[INFO] 页面标题: {title}")
        
        # 截取屏幕截图用于分析
        screenshot_path = "page_screenshot.png"
        page.screenshot(path=screenshot_path, full_page=True)
        print(f"[INFO] 截图已保存: {screenshot_path}")
        
        # 分析页面结构
        page_info = page.evaluate('''() => {
            // 获取所有可能包含目录的元素
            const allElements = document.querySelectorAll('*');
            const navCandidates = [];
            
            for (const el of allElements) {
                const className = (typeof el.className === 'string') ? el.className : '';
                const id = el.id || '';
                
                // 检查是否可能是导航元素
                if (className.includes('nav') || 
                    className.includes('menu') || 
                    className.includes('sidebar') ||
                    className.includes('toc') ||
                    className.includes('catalog') ||
                    id.includes('nav') ||
                    id.includes('menu')) {
                    
                    const links = el.querySelectorAll('a');
                    if (links.length > 2) {  // 至少包含3个链接
                        navCandidates.push({
                            tag: el.tagName,
                            className: className.substring(0, 100),
                            id: id,
                            linkCount: links.length,
                            firstLinks: Array.from(links).slice(0, 3).map(a => ({
                                text: a.textContent.trim().substring(0, 50),
                                href: a.href
                            }))
                        });
                    }
                }
            }
            
            // 按链接数量排序
            navCandidates.sort((a, b) => b.linkCount - a.linkCount);
            
            return {
                title: document.title,
                url: window.location.href,
                navCandidates: navCandidates.slice(0, 10),  // 前10个候选
                bodyClasses: document.body.className,
                allClasses: Array.from(new Set(
                    Array.from(document.querySelectorAll('*'))
                        .map(el => typeof el.className === 'string' ? el.className : '')
                        .filter(c => c && (c.includes('nav') || c.includes('menu') || c.includes('sidebar')))
                )).slice(0, 20)
            };
        }''')
        
        browser.close()
        
        print("\n[INFO] 导航候选元素:")
        for i, candidate in enumerate(page_info['navCandidates']):
            print(f"\n  {i+1}. {candidate['tag']}.{candidate['className']}")
            print(f"     链接数: {candidate['linkCount']}")
            for link in candidate['firstLinks']:
                print(f"     - {link['text'][:30]}... -> {link['href'][:60]}...")
        
        # 保存分析结果
        with open('page_analysis.json', 'w', encoding='utf-8') as f:
            json.dump(page_info, f, ensure_ascii=False, indent=2)
        
        print(f"\n[SUCCESS] 分析结果已保存到: page_analysis.json")
        return page_info


if __name__ == '__main__':
    URL = "https://www.alibabacloud.com/help/zh/model-studio/compatibility-of-openai-with-dashscope"
    analyze_page(URL)
