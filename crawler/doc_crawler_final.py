"""
阿里云帮助文档抓取脚本 - 最终版
使用Playwright点击"Copy as MD"按钮并读取剪贴板
"""

import json
import os
import time
from pathlib import Path
from typing import Dict, List
from playwright.sync_api import sync_playwright, Page, BrowserContext

# 目录结构（从用户提供的列表）
CATALOG_TREE = """准备工作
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
DashScope SDK连接复用配置"""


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
    
    categories = [
        '准备工作', '对话', '图像生成', '图像擦除补全', 'AI试衣OutfitAnyone', '常见问题', 
        '视频生成', 'wan2.2-s2v 图像检测', '图生舞蹈视频-舞动人像AnimateAnyone',
        '图生唱演视频-悦动人像EMO', '图生播报视频-灵动人像LivePortrait',
        '视频口型替换-声动人像VideoRetalk', '图生表情包视频-表情包Emoji',
        '视频风格重绘', '专项模型', '实时多模态', '语音合成', '语音识别', '语音翻译',
        '通用文本向量', '多模态向量', '更多模型', '工具包/框架',
        '模型调优（模型训练）', '更多'
    ]
    
    for line in lines:
        if not line:
            continue
        
        # 检查是否是主分类
        is_category = line in categories
        
        if is_category:
            folder_name = sanitize_filename(line)
            current_path = base / folder_name
            current_path.mkdir(exist_ok=True)
            print(f"[DIR] {folder_name}/")
        else:
            file_name = sanitize_filename(line) + ".md"
            file_path = current_path / file_name
            path_map[line] = str(file_path)
    
    return path_map


def get_markdown_from_clipboard(page: Page) -> str:
    """
    使用navigator.clipboard.readText()读取剪贴板中的Markdown内容
    """
    try:
        result = page.evaluate('''async () => {
            try {
                const text = await navigator.clipboard.readText();
                return { success: true, text: text };
            } catch (e) {
                return { success: false, error: e.toString() };
            }
        }''')
        
        if result.get('success'):
            return result.get('text', '')
        else:
            print(f"[ERROR] Clipboard read failed: {result.get('error')}")
            return ''
    except Exception as e:
        print(f"[ERROR] Evaluation failed: {e}")
        return ''


def crawl_page(context: BrowserContext, url: str, output_path: str) -> bool:
    """
    抓取单个页面
    """
    page = None
    try:
        page = context.new_page()
        
        print(f"[INFO] Loading: {url}")
        page.goto(url, wait_until='networkidle', timeout=60000)
        time.sleep(2)
        
        # 查找并点击 Copy as MD 按钮
        print("[INFO] Clicking 'Copy as MD' button...")
        
        button_clicked = False
        try:
            # 通过JavaScript点击
            result = page.evaluate('''() => {
                const button = document.querySelector('.CopyAsMarkdown--copyButton--SVGoWIG');
                if (button) {
                    button.click();
                    return { success: true };
                }
                return { success: false, error: 'Button not found' };
            }''')
            
            if result.get('success'):
                button_clicked = True
                print("[INFO] Button clicked successfully")
                time.sleep(2)  # 等待复制完成
            else:
                print(f"[WARN] {result.get('error')}")
                
        except Exception as e:
            print(f"[WARN] Click failed: {e}")
        
        if not button_clicked:
            page.close()
            return False
        
        # 读取剪贴板内容
        print("[INFO] Reading clipboard...")
        content = get_markdown_from_clipboard(page)
        
        page.close()
        
        if content and len(content) > 1000:
            # 保存文件
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"[SUCCESS] Saved ({len(content)} chars): {output_path}")
            return True
        else:
            print(f"[ERROR] Content too short: {len(content) if content else 0} chars")
            return False
            
    except Exception as e:
        print(f"[ERROR] Crawl failed: {e}")
        if page:
            page.close()
        return False


def dry_run():
    """Dry Run测试"""
    print("\n" + "="*70)
    print("DRY RUN - Testing 3 pages")
    print("="*70)
    
    test_urls = [
        ("https://www.alibabacloud.com/help/zh/model-studio/compatibility-of-openai-with-dashscope", 
         "../openclaw/docs/alicloud_internaitional_doc/对话/OpenAI Chat.md"),
        ("https://www.alibabacloud.com/help/zh/model-studio/developer-reference/get-api-key",
         "../openclaw/docs/alicloud_internaitional_doc/准备工作/获取API Key.md"),
        ("https://www.alibabacloud.com/help/zh/model-studio/text-generation/models",
         "../openclaw/docs/alicloud_internaitional_doc/对话/千问.md"),
    ]
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, slow_mo=100)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        context.grant_permissions(['clipboard-read', 'clipboard-write'])
        
        success_count = 0
        for url, output_path in test_urls:
            if crawl_page(context, url, output_path):
                success_count += 1
            time.sleep(2)
        
        browser.close()
    
    print(f"\n{'='*70}")
    print(f"DRY RUN Complete: {success_count}/{len(test_urls)} succeeded")
    print("="*70)
    
    return success_count == len(test_urls)


if __name__ == '__main__':
    # 创建目录结构
    base_path = "../openclaw/docs/alicloud_internaitional_doc"
    print("[INFO] Creating directory structure...")
    path_map = create_directory_structure(base_path, CATALOG_TREE)
    print(f"[INFO] Created {len(path_map)} document mappings\n")
    
    # Dry Run
    if dry_run():
        print("\n[SUCCESS] All tests passed! Ready for full crawl.")
    else:
        print("\n[WARN] Some tests failed. Check the errors above.")
