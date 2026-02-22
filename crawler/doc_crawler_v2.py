"""
阿里云帮助文档抓取脚本 V2
使用Playwright直接获取页面内容的Markdown格式
"""

import json
import os
import re
import time
from pathlib import Path
from typing import List, Dict, Optional
from playwright.sync_api import sync_playwright, Page

# 用户提供的目录结构
CATALOG_TREE = """
准备工作
获取API Key
配置API Key到环境变量
安装SDK
对话
千问
OpenAI Chat
OpenAI Responses
DashScope DeepSeek
Kimi
GLM
图像生成
千问-文生图
千问-图像编辑
千问-图像翻译
文生图Z-Image
万相-文生图V2
万相-图像生成与编辑2.6
万相-通用图像编辑2.5
万相-通用图像编辑2.1
图像擦除补全
AI试衣OutfitAnyone
AI试衣-Plus版
AI试衣-图片分割
常见问题
视频生成
万相-图生视频-基于首帧
万相-图生视频-视频特效
万相-图生视频-基于首尾帧
万相-参考生视频
万相-文生视频
万相-通用视频编辑
万相-图生动作
万相-视频换人
万相-数字人
wan2.2-s2v 图像检测
wan2.2-s2v 视频生成
图生舞蹈视频-舞动人像AnimateAnyone
AnimateAnyone 图像检测
AnimateAnyone 动作模板生成
AnimateAnyone 视频生成
图生唱演视频-悦动人像EMO
EMO 图像检测
EMO 视频生成
图生播报视频-灵动人像LivePortrait
LivePortrait 图像检测
LivePortrait 视频生成
视频口型替换-声动人像VideoRetalk
VideoRetalk视频生成
图生表情包视频-表情包Emoji
Emoji 图像检测
Emoji 视频生成
视频风格重绘
专项模型
Qwen-MT 翻译模型
Qwen-Deep-Research 深入研究模型
Qwen-OCR 文字提取模型
实时多模态
客户端事件
服务端事件
Python SDK
Java SDK
实时多模态交互流程
语音合成
实时语音合成（CosyVoice）
Java SDK
Python SDK
WebSocket API
高并发场景
声音复刻
LaTeX 公式转语音
SSML标记语言介绍
音色列表
实时语音合成（Qwen-TTS-Realtime）
客户端事件
服务端事件
Python SDK
Java SDK
实时语音合成交互流程
声音复刻（Qwen）
声音设计（Qwen）
语音合成（Qwen-TTS）
语音识别
实时语音识别（Paraformer）
Java SDK
Python SDK
WebSocket API
实时语音识别高并发场景
实时语音识别（Fun-ASR）
Python SDK
Java SDK
WebSocket API
实时语音识别（Qwen-ASR-Realtime）
客户端事件
服务端事件
Python SDK
Java SDK
交互流程
录音文件识别（Paraformer）
Java SDK
Python SDK
RESTful API
最佳实践
录音文件识别（Fun-ASR）
Python SDK
RESTful API
Java SDK
录音文件识别（Qwen-ASR）
定制热词
语音翻译
实时音视频翻译（Qwen-Livetranslate-Realtime）
客户端事件
服务端事件
Python SDK
Java SDK
音视频翻译-通义千问
通用文本向量
同步接口API详情
多模态向量
多模态向量
更多模型
排序模型（Rerank）
意图理解
工具包/框架
OpenAI兼容-Chat
OpenAI兼容-Responses
OpenAI兼容-Completions
OpenAI兼容-Vision
OpenAI兼容-File
OpenAI兼容-Batch（文件输入）
OpenAI兼容-Batch Chat
OpenAI兼容-Embedding
Anthropic API兼容
模型调优（模型训练）
视频生成模型微调
更多
错误信息
生成临时 API Key
管理异步任务
子业务空间的模型调用
上传文件获取临时URL
DashScope SDK连接复用配置
"""


def sanitize_filename(title: str) -> str:
    """清理文件名中的非法字符"""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        title = title.replace(char, '_')
    return title.strip()


def create_directory_structure(base_path: str, catalog_text: str) -> Dict[str, str]:
    """根据目录文本创建文件夹结构"""
    base = Path(base_path)
    base.mkdir(parents=True, exist_ok=True)
    
    path_map = {}
    current_path = base
    
    lines = [line.strip() for line in catalog_text.strip().split('\n') if line.strip()]
    
    for line in lines:
        if not line:
            continue
            
        # 检测是否是主分类
        is_category = len(line) <= 8 or line in [
            '准备工作', '对话', '图像生成', '视频生成', '专项模型', 
            '实时多模态', '语音合成', '语音识别', '语音翻译',
            '通用文本向量', '多模态向量', '更多模型', '工具包/框架',
            '模型调优（模型训练）', '更多'
        ]
        
        if is_category:
            folder_name = sanitize_filename(line)
            current_path = base / folder_name
            current_path.mkdir(exist_ok=True)
            print(f"[DIR] Created: {current_path}")
        else:
            file_name = sanitize_filename(line) + ".md"
            file_path = current_path / file_name
            path_map[line] = str(file_path)
    
    return path_map


def extract_markdown_via_api(page: Page) -> Optional[str]:
    """
    通过页面JavaScript API获取Markdown内容
    阿里云文档页面可能有内置的转换功能
    """
    try:
        # 尝试通过页面的JS获取Markdown内容
        markdown_content = page.evaluate('''() => {
            // 方法1: 查找可能包含原始Markdown的元素
            const possibleSelectors = [
                '[data-original-markdown]',
                '.markdown-content',
                '[data-markdown]'
            ];
            
            for (const selector of possibleSelectors) {
                const el = document.querySelector(selector);
                if (el && el.textContent) {
                    return el.textContent;
                }
            }
            
            // 方法2: 尝试调用页面上的转换函数（如果存在）
            if (window.convertToMarkdown) {
                return window.convertToMarkdown();
            }
            
            return null;
        }''')
        
        return markdown_content
    except Exception as e:
        print(f"[ERROR] API extraction failed: {e}")
        return None


def convert_html_to_markdown(page: Page) -> str:
    """
    使用Playwright获取文章内容的HTML，然后转换为Markdown
    """
    try:
        # 获取文章内容区域的HTML
        content_html = page.evaluate('''() => {
            const articleSelectors = [
                'article.product-description',
                '.markdown-body',
                '.doc-content',
                'article',
                '[class*="content"]'
            ];
            
            for (const selector of articleSelectors) {
                const el = document.querySelector(selector);
                if (el && el.textContent.length > 500) {
                    return {
                        html: el.innerHTML,
                        text: el.innerText,
                        selector: selector
                    };
                }
            }
            
            // 备用：获取body
            const body = document.querySelector('.doc-content') || document.querySelector('article') || document.body;
            return {
                html: body.innerHTML,
                text: body.innerText,
                selector: 'fallback'
            };
        }''')
        
        return content_html.get('text', '') if content_html else ''
        
    except Exception as e:
        print(f"[ERROR] HTML conversion failed: {e}")
        return ''


def crawl_single_page(url: str, output_path: str, dry_run: bool = False) -> bool:
    """
    抓取单个页面
    """
    print(f"\n{'='*60}")
    print(f"[INFO] Crawling: {url}")
    print(f"[INFO] Output: {output_path}")
    
    if dry_run:
        print("[DRY RUN] Skipping actual download")
        return True
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, slow_mo=50)
            context = browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            page = context.new_page()
            
            # 访问页面
            print("[INFO] Loading page...")
            page.goto(url, wait_until='networkidle', timeout=60000)
            time.sleep(2)  # 等待页面完全加载
            
            # 尝试点击 Copy as MD 按钮并获取剪贴板
            print("[INFO] Attempting to click 'Copy as MD' button...")
            
            try:
                # 查找按钮
                copy_button = page.locator('text=Copy as MD').first
                if copy_button.is_visible(timeout=5000):
                    copy_button.click()
                    print("[INFO] Button clicked, waiting for copy...")
                    time.sleep(2)
                    
                    # 尝试通过剪贴板读取
                    try:
                        import pyperclip
                        clipboard_content = pyperclip.paste()
                        if clipboard_content and len(clipboard_content) > 500:
                            content = clipboard_content
                            print(f"[INFO] Got content from clipboard: {len(content)} chars")
                        else:
                            content = None
                    except:
                        content = None
                    
                    if not content:
                        # 备用：使用JavaScript获取页面内容
                        print("[INFO] Trying JavaScript extraction...")
                        content = convert_html_to_markdown(page)
                else:
                    print("[WARN] Button not visible, using JavaScript extraction...")
                    content = convert_html_to_markdown(page)
                    
            except Exception as e:
                print(f"[WARN] Button click failed: {e}, using fallback...")
                content = convert_html_to_markdown(page)
            
            browser.close()
            
            # 保存文件
            if content and len(content) > 100:
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"[SUCCESS] Saved: {output_path} ({len(content)} chars)")
                return True
            else:
                print(f"[ERROR] Content too short or empty ({len(content) if content else 0} chars)")
                return False
                
    except Exception as e:
        print(f"[ERROR] Crawl failed: {e}")
        return False


def dry_run_test():
    """Dry Run测试"""
    print("\n" + "="*60)
    print("DRY RUN - Testing 3 pages")
    print("="*60)
    
    test_urls = [
        {
            "url": "https://www.alibabacloud.com/help/zh/model-studio/compatibility-of-openai-with-dashscope",
            "title": "OpenAI Chat",
            "category": "对话"
        },
        {
            "url": "https://www.alibabacloud.com/help/zh/model-studio/developer-reference/get-api-key",
            "title": "获取API Key",
            "category": "准备工作"
        },
        {
            "url": "https://www.alibabacloud.com/help/zh/model-studio/text-generation/models",
            "title": "千问",
            "category": "对话"
        }
    ]
    
    base_output = "../openclaw/docs/alicloud_internaitional_doc"
    
    success_count = 0
    for item in test_urls:
        output_path = os.path.join(
            base_output,
            sanitize_filename(item['category']),
            sanitize_filename(item['title']) + ".md"
        )
        
        if crawl_single_page(item['url'], output_path, dry_run=False):
            success_count += 1
        
        time.sleep(2)  # 2秒间隔
    
    print(f"\n{'='*60}")
    print(f"DRY RUN Complete: {success_count}/{len(test_urls)} succeeded")
    print("="*60)
    
    return success_count


if __name__ == '__main__':
    # 创建目录结构
    base_path = "../openclaw/docs/alicloud_internaitional_doc"
    print("[INFO] Creating directory structure...")
    path_map = create_directory_structure(base_path, CATALOG_TREE)
    print(f"[INFO] Created {len(path_map)} document path mappings")
    
    # Dry Run测试
    dry_run_test()
