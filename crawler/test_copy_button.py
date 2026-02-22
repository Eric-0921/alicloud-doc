"""
测试 Copy as MD 按钮的行为
"""

import time
from playwright.sync_api import sync_playwright


def test_copy_button():
    url = "https://www.alibabacloud.com/help/zh/model-studio/compatibility-of-openai-with-dashscope"
    
    with sync_playwright() as p:
        # 使用非无头模式便于调试（可选）
        browser = p.chromium.launch(headless=True, slow_mo=200)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        
        # 授予剪贴板权限
        context.grant_permissions(['clipboard-read', 'clipboard-write'])
        
        page = context.new_page()
        
        print(f"[INFO] Loading: {url}")
        page.goto(url, wait_until='networkidle', timeout=60000)
        time.sleep(3)
        
        # 查找按钮的多种方式
        print("\n[INFO] Looking for Copy as MD button...")
        
        # 方法1: 通过文本查找
        button_locators = [
            page.get_by_text("Copy as MD"),
            page.locator(".CopyAsMarkdown--copyButton--SVGoWIG"),
            page.locator("[class*='CopyAsMarkdown']"),
            page.locator("button:has-text('Copy')"),
        ]
        
        for i, locator in enumerate(button_locators):
            try:
                count = locator.count()
                print(f"  Method {i+1}: Found {count} elements")
                if count > 0:
                    for j in range(min(count, 3)):
                        element = locator.nth(j)
                        if element.is_visible():
                            text = element.text_content() or ""
                            print(f"    - Element {j}: '{text[:50]}...'")
            except Exception as e:
                print(f"  Method {i+1}: Error - {e}")
        
        # 尝试使用JavaScript点击
        print("\n[INFO] Trying JavaScript click...")
        result = page.evaluate('''() => {
            const button = document.querySelector('.CopyAsMarkdown--copyButton--SVGoWIG');
            if (button) {
                console.log('Found button:', button);
                button.click();
                return {
                    found: true,
                    text: button.textContent,
                    className: button.className
                };
            }
            return { found: false };
        }''')
        
        print(f"[INFO] JavaScript click result: {result}")
        
        time.sleep(3)  # 等待复制完成
        
        # 尝试读取剪贴板
        print("\n[INFO] Reading clipboard...")
        try:
            clipboard_content = page.evaluate('''async () => {
                try {
                    const text = await navigator.clipboard.readText();
                    return { success: true, text: text };
                } catch (e) {
                    return { success: false, error: e.toString() };
                }
            }''')
            
            print(f"[INFO] Clipboard result: {clipboard_content.get('success')}")
            if clipboard_content.get('success'):
                text = clipboard_content.get('text', '')
                print(f"[INFO] Content length: {len(text)}")
                print(f"[INFO] First 200 chars: {text[:200]}")
                
                # 检查是否是Markdown格式
                if text.startswith('#') or '**' in text[:500]:
                    print("[SUCCESS] Looks like Markdown!")
                elif text.startswith('<'):
                    print("[WARN] Looks like HTML, not Markdown")
        except Exception as e:
            print(f"[ERROR] Clipboard read failed: {e}")
        
        # 备用：使用Python的pyperclip
        print("\n[INFO] Trying pyperclip...")
        try:
            import pyperclip
            pyperclip_content = pyperclip.paste()
            print(f"[INFO] pyperclip length: {len(pyperclip_content)}")
            print(f"[INFO] First 200 chars: {pyperclip_content[:200]}")
        except Exception as e:
            print(f"[ERROR] pyperclip failed: {e}")
        
        browser.close()


if __name__ == '__main__':
    test_copy_button()
