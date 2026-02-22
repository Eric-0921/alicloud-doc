"""
分批抓取脚本 - 支持断点续传
"""

import os
import time
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, Page, BrowserContext

BASE_URL = "https://www.alibabacloud.com/help/zh/model-studio/"

# 简化的URL映射（先抓取核心文档）
CORE_URLS = {
    # 准备工作
    "准备工作/获取API Key": "developer-reference/get-api-key",
    "准备工作/配置API Key到环境变量": "developer-reference/configure-api-key-through-environment-variables",
    "准备工作/安装SDK": "developer-reference/install-sdk",
    
    # 对话
    "对话/千问": "text-generation/models",
    "对话/OpenAI Chat": "compatibility-of-openai-with-dashscope",
    "对话/OpenAI Responses": "compatibility-of-openai-responses-with-dashscope",
    "对话/DashScope DeepSeek": "use-deepseek",
    "对话/Kimi": "use-kimi",
    "对话/GLM": "use-glm",
    
    # 图像生成
    "图像生成/千问-文生图": "wanx-text-gen-image",
    "图像生成/千问-图像编辑": "qwen-image-edit",
    "图像生成/文生图Z-Image": "use-zimage",
    "图像生成/万相-文生图V2": "text-gen-image-v2",
    
    # 视频生成
    "视频生成/万相-图生视频-基于首帧": "image-to-video-first-frame",
    "视频生成/万相-文生视频": "text-to-video",
    
    # 语音合成
    "语音合成/实时语音合成（CosyVoice）": "cosyvoice-realtime",
    "语音合成/语音合成（Qwen-TTS）": "qwen-tts",
    
    # 语音识别
    "语音识别/实时语音识别（Paraformer）": "paraformer-realtime",
    "语音识别/录音文件识别（Paraformer）": "paraformer-file-recognition",
    
    # 工具包/框架
    "工具包_框架/OpenAI兼容-Chat": "compatibility-of-openai-with-dashscope",
    "工具包_框架/OpenAI兼容-Embedding": "compatibility-of-openai-embedding",
}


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


def crawl_page(context: BrowserContext, relative_path: str, url_suffix: str, base_output: str) -> bool:
    """抓取单个页面"""
    url = BASE_URL + url_suffix
    output_path = os.path.join(base_output, relative_path + ".md")
    
    # 跳过已存在的文件
    if os.path.exists(output_path) and os.path.getsize(output_path) > 1000:
        print(f"[SKIP] {relative_path}")
        return True
    
    page = None
    try:
        page = context.new_page()
        print(f"[CRAWL] {relative_path}", end=" ")
        
        # 访问页面
        page.goto(url, wait_until='domcontentloaded', timeout=60000)
        time.sleep(2)
        
        # 点击按钮
        clicked = page.evaluate('''() => {
            const btn = document.querySelector('.CopyAsMarkdown--copyButton--SVGoWIG');
            if (btn) { btn.click(); return true; }
            return false;
        }''')
        
        if not clicked:
            print("-> [FAIL] No button")
            page.close()
            return False
        
        time.sleep(1.5)
        
        # 读取剪贴板
        content = get_clipboard_content(page)
        page.close()
        
        if content and len(content) > 1000 and '**' in content:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"-> [OK] {len(content)} chars")
            return True
        else:
            print(f"-> [FAIL] Bad content ({len(content) if content else 0} chars)")
            return False
            
    except Exception as e:
        print(f"-> [ERROR] {str(e)[:50]}")
        if page:
            page.close()
        return False


def main():
    base_output = "../openclaw/docs/alicloud_internaitional_doc"
    
    # 加载进度
    progress_file = "crawl_progress.json"
    if os.path.exists(progress_file):
        with open(progress_file, 'r') as f:
            progress = json.load(f)
    else:
        progress = {"completed": [], "failed": []}
    
    # 准备任务
    tasks = [(k, v) for k, v in CORE_URLS.items() 
             if k not in progress["completed"]]
    
    print(f"[INFO] {len(progress['completed'])} done, {len(tasks)} remaining")
    print("="*60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={'width': 1920, 'height': 1080})
        context.grant_permissions(['clipboard-read', 'clipboard-write'])
        
        for i, (path, url_suffix) in enumerate(tasks, 1):
            if crawl_page(context, path, url_suffix, base_output):
                progress["completed"].append(path)
            else:
                progress["failed"].append(path)
            
            # 保存进度
            with open(progress_file, 'w') as f:
                json.dump(progress, f)
            
            time.sleep(2)
        
        browser.close()
    
    print("\n" + "="*60)
    print(f"Done: {len(progress['completed'])} succeeded, {len(progress['failed'])} failed")


if __name__ == '__main__':
    main()
