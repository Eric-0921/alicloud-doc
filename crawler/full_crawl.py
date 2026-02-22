"""
阿里云帮助文档全量抓取脚本
基于用户提供的目录结构和URL模式
"""

import os
import sys
import time
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from playwright.sync_api import sync_playwright, Page, BrowserContext
from urllib.parse import urljoin

# 基础URL
BASE_URL = "https://www.alibabacloud.com/help/zh/model-studio/"

# URL映射表（根据实际页面结构推断）
URL_PATTERNS = {
    # 准备工作
    "获取API Key": "developer-reference/get-api-key",
    "配置API Key到环境变量": "developer-reference/configure-api-key-through-environment-variables",
    "安装SDK": "developer-reference/install-sdk",
    
    # 对话
    "千问": "text-generation/models",
    "OpenAI Chat": "compatibility-of-openai-with-dashscope",
    "OpenAI Responses": "compatibility-of-openai-responses-with-dashscope",
    "DashScope DeepSeek": "use-deepseek",
    "Kimi": "use-kimi",
    "GLM": "use-glm",
    
    # 图像生成
    "千问-文生图": "wanx-text-gen-image",
    "千问-图像编辑": "qwen-image-edit",
    "千问-图像翻译": "qwen-image-translation",
    "文生图Z-Image": "use-zimage",
    "万相-文生图V2": "text-gen-image-v2",
    "万相-图像生成与编辑2.6": "text-gen-image-v2-6",
    "万相-通用图像编辑2.5": "text-gen-image-edit-v2-5",
    "万相-通用图像编辑2.1": "text-gen-image-edit-v2-1",
    
    # 图像擦除补全
    "图像擦除补全": "image-inpainting",
    
    # AI试衣
    "AI试衣OutfitAnyone": "outfit-anyone",
    "AI试衣-Plus版": "outfit-anyone-plus",
    "AI试衣-图片分割": "outfit-anyone-segmentation",
    "常见问题": "outfit-anyone-faq",
    
    # 视频生成
    "万相-图生视频-基于首帧": "image-to-video-first-frame",
    "万相-图生视频-视频特效": "image-to-video-effect",
    "万相-图生视频-基于首尾帧": "image-to-video-first-last-frame",
    "万相-参考生视频": "image-to-video-reference",
    "万相-文生视频": "text-to-video",
    "万相-通用视频编辑": "video-editing",
    "万相-图生动作": "image-to-motion",
    "万相-视频换人": "video-face-swap",
    "万相-数字人": "digital-human",
    
    # wan2.2-s2v
    "wan2.2-s2v 图像检测": "wan2-2-s2v-image-detection",
    "wan2.2-s2v 视频生成": "wan2-2-s2v-video-generation",
    
    # AnimateAnyone
    "图生舞蹈视频-舞动人像AnimateAnyone": "animate-anyone",
    "AnimateAnyone 图像检测": "animate-anyone-image-detection",
    "AnimateAnyone 动作模板生成": "animate-anyone-motion-template",
    "AnimateAnyone 视频生成": "animate-anyone-video-generation",
    
    # EMO
    "图生唱演视频-悦动人像EMO": "emo",
    "EMO 图像检测": "emo-image-detection",
    "EMO 视频生成": "emo-video-generation",
    
    # LivePortrait
    "图生播报视频-灵动人像LivePortrait": "live-portrait",
    "LivePortrait 图像检测": "live-portrait-image-detection",
    "LivePortrait 视频生成": "live-portrait-video-generation",
    
    # VideoRetalk
    "视频口型替换-声动人像VideoRetalk": "video-retalk",
    "VideoRetalk视频生成": "video-retalk-generation",
    
    # Emoji
    "图生表情包视频-表情包Emoji": "emoji-video",
    "Emoji 图像检测": "emoji-image-detection",
    "Emoji 视频生成": "emoji-video-generation",
    
    # 视频风格重绘
    "视频风格重绘": "video-style-repaint",
    
    # 专项模型
    "Qwen-MT 翻译模型": "qwen-mt",
    "Qwen-Deep-Research 深入研究模型": "qwen-deep-research",
    "Qwen-OCR 文字提取模型": "qwen-ocr",
    
    # 实时多模态
    "客户端事件": "realtime-multimodal-client-events",
    "服务端事件": "realtime-multimodal-server-events",
    "Python SDK": "realtime-multimodal-python-sdk",
    "Java SDK": "realtime-multimodal-java-sdk",
    "实时多模态交互流程": "realtime-multimodal-flow",
    
    # 语音合成
    "实时语音合成（CosyVoice）": "cosyvoice-realtime",
    "声音复刻": "voice-cloning",
    "LaTeX 公式转语音": "latex-to-speech",
    "SSML标记语言介绍": "ssml-intro",
    "音色列表": "voice-list",
    "实时语音合成（Qwen-TTS-Realtime）": "qwen-tts-realtime",
    "声音复刻（Qwen）": "qwen-voice-cloning",
    "声音设计（Qwen）": "qwen-voice-design",
    "语音合成（Qwen-TTS）": "qwen-tts",
    
    # 语音识别
    "实时语音识别（Paraformer）": "paraformer-realtime",
    "实时语音识别高并发场景": "paraformer-realtime-concurrency",
    "实时语音识别（Fun-ASR）": "funasr-realtime",
    "实时语音识别（Qwen-ASR-Realtime）": "qwen-asr-realtime",
    "交互流程": "asr-interaction-flow",
    "录音文件识别（Paraformer）": "paraformer-file-recognition",
    "最佳实践": "asr-best-practices",
    "录音文件识别（Fun-ASR）": "funasr-file-recognition",
    "录音文件识别（Qwen-ASR）": "qwen-asr-file",
    "定制热词": "custom-hotwords",
    
    # 语音翻译
    "实时音视频翻译（Qwen-Livetranslate-Realtime）": "qwen-livetranslate-realtime",
    "音视频翻译-通义千问": "qwen-av-translation",
    
    # 向量
    "同步接口API详情": "text-embedding-api",
    "多模态向量": "multimodal-embedding",
    
    # 更多模型
    "排序模型（Rerank）": "text-rerank",
    "意图理解": "intent-understanding",
    
    # 工具包/框架
    "OpenAI兼容-Chat": "compatibility-of-openai-with-dashscope",
    "OpenAI兼容-Responses": "compatibility-of-openai-responses-with-dashscope",
    "OpenAI兼容-Completions": "compatibility-of-openai-legacy",
    "OpenAI兼容-Vision": "compatibility-of-openai-vision",
    "OpenAI兼容-File": "compatibility-of-openai-file",
    "OpenAI兼容-Batch（文件输入）": "compatibility-of-openai-batch",
    "OpenAI兼容-Batch Chat": "compatibility-of-openai-batch-chat",
    "OpenAI兼容-Embedding": "compatibility-of-openai-embedding",
    "Anthropic API兼容": "compatibility-of-anthropic",
    
    # 模型调优
    "视频生成模型微调": "video-generation-finetuning",
    
    # 更多
    "错误信息": "error-codes",
    "生成临时 API Key": "generate-temp-api-key",
    "管理异步任务": "async-task-management",
    "子业务空间的模型调用": "sub-workspace-model-call",
    "上传文件获取临时URL": "upload-file-temp-url",
    "DashScope SDK连接复用配置": "dashscope-connection-pool",
}


def sanitize_filename(title: str) -> str:
    """清理文件名中的非法字符"""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        title = title.replace(char, '_')
    return title.strip()


def create_directory_structure(base_path: str) -> Dict[str, str]:
    """创建目录结构并返回路径映射"""
    base = Path(base_path)
    base.mkdir(parents=True, exist_ok=True)
    
    # 定义分类
    categories = {
        "准备工作": ["获取API Key", "配置API Key到环境变量", "安装SDK"],
        "对话": ["千问", "OpenAI Chat", "OpenAI Responses", "DashScope DeepSeek", "Kimi", "GLM"],
        "图像生成": ["千问-文生图", "千问-图像编辑", "千问-图像翻译", "文生图Z-Image", 
                   "万相-文生图V2", "万相-图像生成与编辑2.6", "万相-通用图像编辑2.5", 
                   "万相-通用图像编辑2.1"],
        "图像擦除补全": ["图像擦除补全"],
        "AI试衣OutfitAnyone": ["AI试衣OutfitAnyone", "AI试衣-Plus版", "AI试衣-图片分割", "常见问题"],
        "视频生成": ["万相-图生视频-基于首帧", "万相-图生视频-视频特效", "万相-图生视频-基于首尾帧",
                   "万相-参考生视频", "万相-文生视频", "万相-通用视频编辑", "万相-图生动作",
                   "万相-视频换人", "万相-数字人"],
        "wan2.2-s2v 图像检测": ["wan2.2-s2v 图像检测", "wan2.2-s2v 视频生成"],
        "图生舞蹈视频-舞动人像AnimateAnyone": ["图生舞蹈视频-舞动人像AnimateAnyone", "AnimateAnyone 图像检测",
                                              "AnimateAnyone 动作模板生成", "AnimateAnyone 视频生成"],
        "图生唱演视频-悦动人像EMO": ["图生唱演视频-悦动人像EMO", "EMO 图像检测", "EMO 视频生成"],
        "图生播报视频-灵动人像LivePortrait": ["图生播报视频-灵动人像LivePortrait", "LivePortrait 图像检测",
                                              "LivePortrait 视频生成"],
        "视频口型替换-声动人像VideoRetalk": ["视频口型替换-声动人像VideoRetalk", "VideoRetalk视频生成"],
        "图生表情包视频-表情包Emoji": ["图生表情包视频-表情包Emoji", "Emoji 图像检测", "Emoji 视频生成"],
        "视频风格重绘": ["视频风格重绘"],
        "专项模型": ["Qwen-MT 翻译模型", "Qwen-Deep-Research 深入研究模型", "Qwen-OCR 文字提取模型"],
        "实时多模态": ["客户端事件", "服务端事件", "Python SDK", "Java SDK", "实时多模态交互流程"],
        "语音合成": ["实时语音合成（CosyVoice）", "声音复刻", "LaTeX 公式转语音", "SSML标记语言介绍",
                   "音色列表", "实时语音合成（Qwen-TTS-Realtime）", "声音复刻（Qwen）", 
                   "声音设计（Qwen）", "语音合成（Qwen-TTS）"],
        "语音识别": ["实时语音识别（Paraformer）", "实时语音识别高并发场景", "实时语音识别（Fun-ASR）",
                   "实时语音识别（Qwen-ASR-Realtime）", "交互流程", "录音文件识别（Paraformer）",
                   "最佳实践", "录音文件识别（Fun-ASR）", "录音文件识别（Qwen-ASR）", "定制热词"],
        "语音翻译": ["实时音视频翻译（Qwen-Livetranslate-Realtime）", "音视频翻译-通义千问"],
        "通用文本向量": ["同步接口API详情"],
        "多模态向量": ["多模态向量"],
        "更多模型": ["排序模型（Rerank）", "意图理解"],
        "工具包/框架": ["OpenAI兼容-Chat", "OpenAI兼容-Responses", "OpenAI兼容-Completions",
                      "OpenAI兼容-Vision", "OpenAI兼容-File", "OpenAI兼容-Batch（文件输入）",
                      "OpenAI兼容-Batch Chat", "OpenAI兼容-Embedding", "Anthropic API兼容"],
        "模型调优（模型训练）": ["视频生成模型微调"],
        "更多": ["错误信息", "生成临时 API Key", "管理异步任务", "子业务空间的模型调用",
               "上传文件获取临时URL", "DashScope SDK连接复用配置"],
    }
    
    path_map = {}
    
    for category, items in categories.items():
        # 创建分类目录
        category_path = base / sanitize_filename(category)
        category_path.mkdir(exist_ok=True)
        print(f"[DIR] {category}/")
        
        for item in items:
            if item in URL_PATTERNS:
                file_path = category_path / (sanitize_filename(item) + ".md")
                path_map[item] = str(file_path)
    
    return path_map


def get_markdown_from_clipboard(page: Page) -> str:
    """读取剪贴板中的Markdown内容"""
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


def crawl_single_page(context: BrowserContext, url: str, title: str, output_path: str) -> bool:
    """抓取单个页面"""
    page = None
    try:
        page = context.new_page()
        
        print(f"[Crawling] {title}")
        print(f"[URL] {url}")
        
        # 访问页面，增加超时时间
        page.goto(url, wait_until='domcontentloaded', timeout=90000)
        time.sleep(3)  # 等待页面完全加载
        
        # 点击 Copy as MD 按钮
        clicked = page.evaluate('''() => {
            const button = document.querySelector('.CopyAsMarkdown--copyButton--SVGoWIG');
            if (button) {
                button.click();
                return { success: true };
            }
            return { success: false, error: 'Button not found' };
        }''')
        
        if not clicked.get('success'):
            print(f"[WARN] Button not found for: {title}")
            page.close()
            return False
        
        time.sleep(2)  # 等待复制完成
        
        # 读取剪贴板内容
        content = get_markdown_from_clipboard(page)
        page.close()
        
        if content and len(content) > 500:
            # 验证是否是Markdown格式
            is_markdown = ('**' in content or 
                          content.startswith('#') or 
                          '##' in content[:1000])
            
            if not is_markdown:
                print(f"[WARN] Content doesn't look like Markdown for: {title}")
                return False
            
            # 保存文件
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"[SUCCESS] {title} ({len(content)} chars)")
            return True
        else:
            print(f"[ERROR] Content too short for: {title} ({len(content) if content else 0} chars)")
            return False
            
    except Exception as e:
        print(f"[ERROR] Failed to crawl {title}: {e}")
        if page:
            page.close()
        return False


def main():
    """主函数"""
    base_path = "../openclaw/docs/alicloud_internaitional_doc"
    
    # 创建目录结构
    print("[INFO] Creating directory structure...")
    path_map = create_directory_structure(base_path)
    print(f"[INFO] Created {len(path_map)} document mappings\n")
    
    # 准备抓取任务
    tasks = []
    for title, path in path_map.items():
        if title in URL_PATTERNS:
            url = BASE_URL + URL_PATTERNS[title]
            tasks.append((title, url, path))
    
    print(f"[INFO] Starting full crawl of {len(tasks)} pages...")
    print("="*70)
    
    # 统计数据
    stats = {"success": 0, "failed": 0, "skipped": 0}
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, slow_mo=100)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        context.grant_permissions(['clipboard-read', 'clipboard-write'])
        
        for i, (title, url, output_path) in enumerate(tasks, 1):
            print(f"\n[{i}/{len(tasks)}] ", end="")
            
            if crawl_single_page(context, url, title, output_path):
                stats["success"] += 1
            else:
                stats["failed"] += 1
            
            # 每页间隔2秒
            time.sleep(2)
        
        browser.close()
    
    # 输出统计
    print("\n" + "="*70)
    print("CRAWL COMPLETE")
    print("="*70)
    print(f"Success: {stats['success']}/{len(tasks)}")
    print(f"Failed:  {stats['failed']}/{len(tasks)}")
    
    # 保存失败记录
    if stats['failed'] > 0:
        print("\n[INFO] Some pages failed to crawl. Check the log above.")


if __name__ == '__main__':
    main()
