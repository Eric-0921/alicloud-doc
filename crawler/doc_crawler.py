"""
阿里云帮助文档抓取脚本 - 主控脚本
功能：
1. 加载目录结构
2. 管理抓取任务
3. 分发任务给子代理
"""

import json
import os
import time
from pathlib import Path
from typing import List, Dict
from playwright.sync_api import sync_playwright, Page
import pyperclip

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


def generate_url_mapping():
    """
    生成标题到URL的映射
    基于用户提供的起始URL模式推断
    """
    base_url = "https://www.alibabacloud.com/help/zh/model-studio/"
    
    # 从用户提供的URL反向推断slug映射
    url_mapping = {
        "OpenAI Chat": "compatibility-of-openai-with-dashscope",
        # 其他映射需要在实际抓取中动态发现或通过模式推断
    }
    
    return url_mapping


def sanitize_filename(title: str) -> str:
    """清理文件名中的非法字符"""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        title = title.replace(char, '_')
    return title.strip()


def create_directory_structure(base_path: str, catalog_text: str) -> Dict[str, str]:
    """
    根据目录文本创建文件夹结构
    返回：{标题: 文件路径}
    """
    base = Path(base_path)
    base.mkdir(parents=True, exist_ok=True)
    
    path_map = {}
    current_path = base
    
    lines = [line.strip() for line in catalog_text.strip().split('\n') if line.strip()]
    
    # 简单的层级检测（基于常见模式）
    for line in lines:
        if not line:
            continue
            
        # 检测是否是主分类（短标题或特定关键词）
        is_category = len(line) <= 8 or line in ['准备工作', '对话', '图像生成', '视频生成', '专项模型', '语音合成', '语音识别', '更多']
        
        if is_category:
            # 创建分类文件夹
            folder_name = sanitize_filename(line)
            current_path = base / folder_name
            current_path.mkdir(exist_ok=True)
            print(f"[DIR] 创建目录: {current_path}")
        else:
            # 创建文件路径
            file_name = sanitize_filename(line) + ".md"
            file_path = current_path / file_name
            path_map[line] = str(file_path)
    
    return path_map


def click_copy_as_md(page: Page, timeout: int = 10000) -> bool:
    """
    点击"Copy as MD"按钮
    """
    try:
        # 等待按钮出现
        copy_button = page.locator('.CopyAsMarkdown--copyButton--SVGoWIG, [class*="CopyAsMarkdown"]').first
        
        if copy_button.is_visible():
            print("[INFO] 找到 Copy as MD 按钮，正在点击...")
            copy_button.click()
            time.sleep(1.5)  # 等待复制完成
            return True
        else:
            print("[WARN] 未找到 Copy as MD 按钮")
            return False
            
    except Exception as e:
        print(f"[ERROR] 点击按钮失败: {e}")
        return False


def get_clipboard_content() -> str:
    """获取剪贴板内容"""
    try:
        content = pyperclip.paste()
        return content
    except Exception as e:
        print(f"[ERROR] 获取剪贴板失败: {e}")
        return ""


def crawl_page(url: str, output_path: str, dry_run: bool = False) -> bool:
    """
    抓取单个页面
    
    Args:
        url: 页面URL
        output_path: 输出文件路径
        dry_run: 是否为测试模式（不实际保存文件）
    
    Returns:
        bool: 是否成功
    """
    print(f"\n{'='*60}")
    print(f"[INFO] 正在抓取: {url}")
    print(f"[INFO] 输出路径: {output_path}")
    
    if dry_run:
        print("[DRY RUN] 测试模式，不保存文件")
        return True
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, slow_mo=100)
            context = browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            
            # 授予剪贴板权限
            context.grant_permissions(['clipboard-read', 'clipboard-write'])
            
            page = context.new_page()
            
            # 访问页面
            page.goto(url, wait_until='networkidle', timeout=60000)
            time.sleep(3)  # 等待页面完全加载
            
            # 点击 Copy as MD 按钮
            if click_copy_as_md(page):
                # 获取剪贴板内容
                content = get_clipboard_content()
                
                if content and len(content) > 100:
                    # 确保输出目录存在
                    os.makedirs(os.path.dirname(output_path), exist_ok=True)
                    
                    # 保存文件
                    with open(output_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    
                    print(f"[SUCCESS] 已保存: {output_path} ({len(content)} 字符)")
                    browser.close()
                    return True
                else:
                    print(f"[ERROR] 剪贴板内容为空或太短 ({len(content) if content else 0} 字符)")
            else:
                print("[ERROR] 无法点击 Copy as MD 按钮")
            
            browser.close()
            return False
            
    except Exception as e:
        print(f"[ERROR] 抓取失败: {e}")
        return False


def dry_run_test():
    """Dry Run测试"""
    print("\n" + "="*60)
    print("DRY RUN - 测试抓取3-5个页面")
    print("="*60)
    
    # 测试URL列表（基于用户提供的起始URL）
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
            "url": "https://www.alibabacloud.com/help/zh/model-studio/developer-reference/configure-api-key-through-environment-variables",
            "title": "配置API Key到环境变量",
            "category": "准备工作"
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
        
        if crawl_page(item['url'], output_path, dry_run=False):
            success_count += 1
        
        time.sleep(2)  # 间隔2秒
    
    print(f"\n{'='*60}")
    print(f"DRY RUN 完成: {success_count}/{len(test_urls)} 成功")
    print("="*60)
    
    return success_count == len(test_urls)


if __name__ == '__main__':
    # 首先创建目录结构
    base_path = "../openclaw/docs/alicloud_internaitional_doc"
    print("[INFO] 创建目录结构...")
    path_map = create_directory_structure(base_path, CATALOG_TREE)
    print(f"[INFO] 创建了 {len(path_map)} 个文档路径映射")
    
    # Dry Run测试
    dry_run_test()
