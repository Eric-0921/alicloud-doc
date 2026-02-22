"""
全量抓取脚本 V2 - 支持断点续传和错误记录
"""

import json
import os
import time
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright, Page, BrowserContext

# 加载URL列表
with open('url_mapping_flat.json', 'r', encoding='utf-8') as f:
    URLS = json.load(f)

BASE_OUTPUT = "../openclaw/docs/alicloud_internaitional_doc"
PROGRESS_FILE = "crawl_progress_v2.json"
RATE_LIMIT = 2  # 秒


def sanitize_filename(title: str) -> str:
    """清理文件名"""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        title = title.replace(char, '_')
    return title.strip()


def load_progress():
    """加载进度"""
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"completed": [], "failed": [], "skipped": []}


def save_progress(progress):
    """保存进度"""
    with open(PROGRESS_FILE, 'w', encoding='utf-8') as f:
        json.dump(progress, f, ensure_ascii=False, indent=2)


def get_clipboard_content(page: Page) -> str:
    """读取剪贴板"""
    try:
        result = page.evaluate('''async () => {
            try {
                const text = await navigator.clipboard.readText();
                return { success: true, text: text };
            } catch (e) {
                return { success: false, error: e.toString() };
            }
        }''')
        return result.get('text', '') if result.get('success') else ''
    except:
        return ''


def find_and_click_button(page: Page) -> bool:
    """多种方式查找并点击按钮"""
    try:
        # 方法1: 精确选择器
        result = page.evaluate('''() => {
            const btn = document.querySelector('.CopyAsMarkdown--copyButton--SVGoWIG');
            if (btn) {
                btn.click();
                return { success: true, method: 'exact' };
            }
            
            // 方法2: 包含Copy文本的按钮
            const buttons = document.querySelectorAll('button, span[role="button"]');
            for (const btn of buttons) {
                if (btn.textContent && btn.textContent.includes('Copy as MD')) {
                    btn.click();
                    return { success: true, method: 'text' };
                }
            }
            
            // 方法3: 类名包含CopyAsMarkdown
            const btns = document.querySelectorAll('[class*="CopyAsMarkdown"]');
            if (btns.length > 0) {
                btns[0].click();
                return { success: true, method: 'class' };
            }
            
            return { success: false };
        }''')
        
        return result.get('success', False)
    except:
        return False


def crawl_page(context: BrowserContext, path_key: str, url: str, progress: dict) -> bool:
    """抓取单个页面"""
    # 跳过已完成的
    if path_key in progress["completed"]:
        print(f"[SKIP] {path_key}")
        progress["skipped"].append(path_key)
        return True
    
    parts = path_key.split('/')
    category = parts[0]
    title = parts[1] if len(parts) > 1 else parts[0]
    
    output_path = os.path.join(BASE_OUTPUT, sanitize_filename(category), sanitize_filename(title) + ".md")
    
    # 如果文件已存在且有效，跳过
    if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
        print(f"[EXIST] {path_key}")
        progress["completed"].append(path_key)
        return True
    
    page = None
    try:
        page = context.new_page()
        print(f"[CRAWL] {path_key}", end=" ")
        
        # 访问页面
        page.goto(url, wait_until='domcontentloaded', timeout=60000)
        time.sleep(2)
        
        # 查找并点击按钮
        if not find_and_click_button(page):
            print(f"-> [FAIL] No button")
            progress["failed"].append({"path": path_key, "url": url, "reason": "No button"})
            page.close()
            return False
        
        time.sleep(1.5)
        
        # 读取剪贴板
        content = get_clipboard_content(page)
        page.close()
        
        if content and len(content) > 1000:
            # 验证Markdown格式
            is_markdown = '**' in content or content.startswith('#') or '##' in content[:500]
            
            if is_markdown:
                # 保存文件
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                print(f"-> [OK] {len(content)} chars")
                progress["completed"].append(path_key)
                return True
            else:
                print(f"-> [FAIL] Not Markdown")
                progress["failed"].append({"path": path_key, "url": url, "reason": "Not Markdown"})
                return False
        else:
            print(f"-> [FAIL] Too short ({len(content) if content else 0} chars)")
            progress["failed"].append({"path": path_key, "url": url, "reason": f"Too short ({len(content) if content else 0} chars)"})
            return False
            
    except Exception as e:
        error_msg = str(e)[:50]
        print(f"-> [ERROR] {error_msg}")
        progress["failed"].append({"path": path_key, "url": url, "reason": error_msg})
        if page:
            page.close()
        return False


def main():
    progress = load_progress()
    
    print("="*70)
    print("FULL CRAWL - Starting")
    print("="*70)
    print(f"Total URLs: {len(URLS)}")
    print(f"Already completed: {len(progress['completed'])}")
    print(f"Previously failed: {len(progress['failed'])}")
    print(f"Rate limit: {RATE_LIMIT} seconds between requests")
    print("="*70)
    print()
    
    # 准备任务列表（按分类排序）
    tasks = [(k, v) for k, v in URLS.items() if k not in progress["completed"]]
    
    print(f"Remaining tasks: {len(tasks)}")
    print()
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, slow_mo=100)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        context.grant_permissions(['clipboard-read', 'clipboard-write'])
        
        for i, (path_key, url) in enumerate(tasks, 1):
            print(f"[{i}/{len(tasks)}] ", end="")
            
            crawl_page(context, path_key, url, progress)
            save_progress(progress)
            
            # 每10个保存一次并显示进度
            if i % 10 == 0:
                print(f"\n[PROGRESS] {len(progress['completed'])}/{len(URLS)} completed, {len(progress['failed'])} failed\n")
            
            time.sleep(RATE_LIMIT)
        
        browser.close()
    
    # 最终统计
    print("\n" + "="*70)
    print("CRAWL COMPLETE")
    print("="*70)
    print(f"Total: {len(URLS)}")
    print(f"Success: {len(progress['completed'])}")
    print(f"Failed: {len(progress['failed'])}")
    print(f"Success rate: {len(progress['completed'])/len(URLS)*100:.1f}%")
    
    # 保存失败列表
    if progress['failed']:
        failed_file = f"failed_urls_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(failed_file, 'w', encoding='utf-8') as f:
            json.dump(progress['failed'], f, ensure_ascii=False, indent=2)
        print(f"\nFailed URLs saved to: {failed_file}")


if __name__ == '__main__':
    main()
