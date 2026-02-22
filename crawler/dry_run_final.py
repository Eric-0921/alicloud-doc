"""
最终Dry Run - 验证URL列表有效性
从103个URL中抽样测试
"""

import json
import os
import time
from pathlib import Path
from playwright.sync_api import sync_playwright, Page, BrowserContext

# 加载URL列表
with open('url_mapping_flat.json', 'r', encoding='utf-8') as f:
    URLS = json.load(f)

BASE_OUTPUT = "../openclaw/docs/alicloud_internaitional_doc"


def sanitize_filename(title: str) -> str:
    """清理文件名"""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        title = title.replace(char, '_')
    return title.strip()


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


def crawl_page(context: BrowserContext, path_key: str, url: str) -> dict:
    """抓取单个页面"""
    parts = path_key.split('/')
    category = parts[0]
    title = parts[1] if len(parts) > 1 else parts[0]
    
    output_path = os.path.join(BASE_OUTPUT, sanitize_filename(category), sanitize_filename(title) + ".md")
    
    result = {
        "path": path_key,
        "url": url,
        "success": False,
        "chars": 0,
        "error": None
    }
    
    page = None
    try:
        page = context.new_page()
        print(f"[TEST] {path_key}", end=" ")
        
        # 访问页面
        page.goto(url, wait_until='domcontentloaded', timeout=60000)
        time.sleep(2)
        
        # 检查页面标题
        title_text = page.title()
        
        # 点击 Copy as MD 按钮
        clicked = page.evaluate('''() => {
            const btn = document.querySelector('.CopyAsMarkdown--copyButton--SVGoWIG');
            if (btn) { btn.click(); return true; }
            return false;
        }''')
        
        if not clicked:
            result["error"] = "No Copy as MD button"
            print(f"-> [FAIL] No button")
            page.close()
            return result
        
        time.sleep(1.5)
        
        # 读取剪贴板
        content = get_clipboard_content(page)
        page.close()
        
        if content and len(content) > 1000:
            # 验证Markdown格式
            is_markdown = '**' in content or content.startswith('#') or '##' in content[:500]
            
            if is_markdown:
                # 保存文件（Dry Run也保存以便检查）
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                result["success"] = True
                result["chars"] = len(content)
                print(f"-> [OK] {len(content)} chars")
            else:
                result["error"] = "Not valid Markdown"
                print(f"-> [FAIL] Not Markdown ({len(content)} chars)")
        else:
            result["error"] = f"Content too short ({len(content) if content else 0} chars)"
            print(f"-> [FAIL] Too short ({len(content) if content else 0} chars)")
            
    except Exception as e:
        result["error"] = str(e)[:50]
        print(f"-> [ERROR] {str(e)[:50]}")
        if page:
            page.close()
    
    return result


def main():
    # 选择10个代表性样本进行测试
    test_samples = [
        # 准备工作
        "准备工作/获取API Key",
        # 对话
        "对话/OpenAI Chat",
        "对话/千问",
        # 图像生成
        "图像生成/万相-文生图V2",
        # 视频生成
        "视频生成/万相-文生视频",
        # 专项模型
        "专项模型/Qwen-Deep-Research 深入研究模型",
        # 语音合成
        "语音合成/语音合成（Qwen-TTS）",
        # 语音识别
        "语音识别/实时语音识别（Paraformer）",
        # 工具包
        "工具包_框架/OpenAI兼容-Embedding",
        # 更多
        "更多/错误信息"
    ]
    
    print("="*70)
    print("FINAL DRY RUN - Testing 10 representative URLs")
    print("="*70)
    print(f"Total URLs in list: {len(URLS)}")
    print()
    
    results = []
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, slow_mo=100)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        context.grant_permissions(['clipboard-read', 'clipboard-write'])
        
        for i, path_key in enumerate(test_samples, 1):
            if path_key not in URLS:
                print(f"[{i}/{len(test_samples)}] {path_key} -> [SKIP] Not in URL list")
                continue
            
            url = URLS[path_key]
            print(f"[{i}/{len(test_samples)}] ", end="")
            
            result = crawl_page(context, path_key, url)
            results.append(result)
            
            time.sleep(2)
        
        browser.close()
    
    # 输出统计
    print("\n" + "="*70)
    print("DRY RUN SUMMARY")
    print("="*70)
    
    success = sum(1 for r in results if r["success"])
    failed = sum(1 for r in results if not r["success"])
    
    print(f"Success: {success}/{len(results)}")
    print(f"Failed:  {failed}/{len(results)}")
    
    if failed > 0:
        print("\nFailed items:")
        for r in results:
            if not r["success"]:
                print(f"  - {r['path']}: {r['error']}")
    
    # 如果成功率>=80%，建议继续全量抓取
    success_rate = success / len(results) if results else 0
    print(f"\nSuccess rate: {success_rate*100:.1f}%")
    
    if success_rate >= 0.8:
        print("\n[RECOMMENDATION] Success rate >= 80%. Ready for full crawl!")
        return True
    else:
        print("\n[WARNING] Success rate < 80%. Review failed URLs before full crawl.")
        return False


if __name__ == '__main__':
    main()
