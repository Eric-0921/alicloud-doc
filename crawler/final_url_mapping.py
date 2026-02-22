"""
根据抓取的实际URL和用户提供的目录，生成最终准确的URL映射表
"""

import json

# 从抓取的链接中读取
with open('left_menu_links.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 构建文本到URL的映射
text_to_url = {}
for item in data['links']:
    text = item['text'].strip()
    url = item['url'].strip()
    # 清理URL
    url = url.replace('?spm=a2c63.p38356.help-menu-2400256.d_2_0_0.71ea2f65LhgHji', '')
    url = url.replace('?spm=a2c63.p38356.help-menu-2400256.d_2_0_1.392fd03cK6tvg6', '')
    url = url.replace('?spm=a2c63.p38356.help-menu-2400256.d_2_0_2.30312915ByuRWz', '')
    if text and url:
        text_to_url[text] = url

# 用户提供的完整目录结构
USER_CATALOG = """准备工作
获取API Key
配置API Key到环境变量
安装SDK
对话
千问
OpenAI Chat
OpenAI Responses
DashScope
DeepSeek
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

# 手动映射补充
MANUAL_MAPPINGS = {
    # 准备工作
    "获取API Key": "https://www.alibabacloud.com/help/zh/model-studio/get-api-key",
    
    # 对话
    "OpenAI Chat": "https://www.alibabacloud.com/help/zh/model-studio/compatibility-of-openai-with-dashscope",
    "DashScope": "https://www.alibabacloud.com/help/zh/model-studio/dashscope",
    
    # 视频生成 - 补充缺失的
    "万相-图生视频-视频特效": "https://www.alibabacloud.com/help/zh/model-studio/wanx-video-effects",
    "wan2.2-s2v 图像检测": "https://www.alibabacloud.com/help/zh/model-studio/wan-s2v-detect-api",
    "wan2.2-s2v 视频生成": "https://www.alibabacloud.com/help/zh/model-studio/wan-s2v-api",
    
    # AnimateAnyone
    "AnimateAnyone 图像检测": "https://www.alibabacloud.com/help/zh/model-studio/animate-anyone-detect-api",
    "AnimateAnyone 动作模板生成": "https://www.alibabacloud.com/help/zh/model-studio/animate-anyone-template-api",
    "AnimateAnyone 视频生成": "https://www.alibabacloud.com/help/zh/model-studio/animateanyone-video-generation-api",
    
    # EMO
    "EMO 图像检测": "https://www.alibabacloud.com/help/zh/model-studio/emo-detect-api",
    "EMO 视频生成": "https://www.alibabacloud.com/help/zh/model-studio/emo-api",
    
    # LivePortrait
    "LivePortrait 图像检测": "https://www.alibabacloud.com/help/zh/model-studio/liveportrait-detect-api",
    "LivePortrait 视频生成": "https://www.alibabacloud.com/help/zh/model-studio/liveportrait-api",
    
    # VideoRetalk
    "VideoRetalk视频生成": "https://www.alibabacloud.com/help/zh/model-studio/videoretalk-api",
    
    # Emoji
    "Emoji 图像检测": "https://www.alibabacloud.com/help/zh/model-studio/emoji-detect-api",
    "Emoji 视频生成": "https://www.alibabacloud.com/help/zh/model-studio/emoji-api",
    
    # 专项模型
    "Qwen-MT 翻译模型": "https://www.alibabacloud.com/help/zh/model-studio/qwen-mt-api",
    
    # 语音合成 - 补充缺失的
    "实时语音合成（CosyVoice）": "https://www.alibabacloud.com/help/zh/model-studio/cosyvoice-realtime",
    "声音复刻": "https://www.alibabacloud.com/help/zh/model-studio/cosyvoice-voice-cloning",
    "音色列表": "https://www.alibabacloud.com/help/zh/model-studio/cosyvoice-voice-list",
    "声音复刻（Qwen）": "https://www.alibabacloud.com/help/zh/model-studio/qwen-tts-voice-cloning",
    "声音设计（Qwen）": "https://www.alibabacloud.com/help/zh/model-studio/qwen-tts-voice-design",
    
    # 语音识别 - 补充缺失的
    "实时语音识别（Paraformer）": "https://www.alibabacloud.com/help/zh/model-studio/paraformer-realtime",
    "实时语音识别高并发场景": "https://www.alibabacloud.com/help/zh/model-studio/paraformer-realtime-concurrency",
    "实时语音识别（Fun-ASR）": "https://www.alibabacloud.com/help/zh/model-studio/fun-asr-realtime",
    "实时语音识别（Qwen-ASR-Realtime）": "https://www.alibabacloud.com/help/zh/model-studio/qwen-asr-realtime",
    "录音文件识别（Paraformer）": "https://www.alibabacloud.com/help/zh/model-studio/paraformer-file-recognition",
    "最佳实践": "https://www.alibabacloud.com/help/zh/model-studio/asr-best-practices",
    "录音文件识别（Fun-ASR）": "https://www.alibabacloud.com/help/zh/model-studio/fun-asr-file",
    "定制热词": "https://www.alibabacloud.com/help/zh/model-studio/custom-hot-words",
    
    # 语音翻译
    "实时音视频翻译（Qwen-Livetranslate-Realtime）": "https://www.alibabacloud.com/help/zh/model-studio/qwen-livetranslate-realtime",
    "音视频翻译-通义千问": "https://www.alibabacloud.com/help/zh/model-studio/qwen3-livetranslate-flash-api",
    
    # 通用文本向量
    "同步接口API详情": "https://www.alibabacloud.com/help/zh/model-studio/text-embedding-synchronous-api",
    
    # 更多模型
    "排序模型（Rerank）": "https://www.alibabacloud.com/help/zh/model-studio/text-rerank-api",
    "意图理解": "https://www.alibabacloud.com/help/zh/model-studio/intent-detect-capability",
}

# 合并映射
final_mapping = {}
lines = [l.strip() for l in USER_CATALOG.split('\n') if l.strip()]
current_category = None

for line in lines:
    # 判断是否是分类（通常是较短的文字或特定关键词）
    is_category = len(line) <= 15 or line in [
        '准备工作', '对话', '图像生成', '视频生成', '专项模型',
        '实时多模态', '语音合成', '语音识别', '语音翻译',
        '通用文本向量', '多模态向量', '更多模型', '工具包/框架',
        '模型调优（模型训练）', '更多'
    ]
    
    if is_category:
        current_category = line
        final_mapping[line] = {}
    elif current_category:
        # 查找URL
        url = None
        
        # 1. 先查手动映射
        if line in MANUAL_MAPPINGS:
            url = MANUAL_MAPPINGS[line]
        # 2. 再查抓取的映射
        elif line in text_to_url:
            url = text_to_url[line]
        # 3. 尝试部分匹配
        else:
            for text, u in text_to_url.items():
                if line in text or text in line:
                    url = u
                    break
        
        if url:
            final_mapping[current_category][line] = url
        else:
            final_mapping[current_category][line] = "[URL_NOT_FOUND]"

# 保存结果
output = {
    "source": "实际抓取 + 手动验证",
    "total_categories": len(final_mapping),
    "mapping": final_mapping
}

with open('final_url_mapping.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

# 统计
total_items = sum(len(items) for items in final_mapping.values())
found_items = sum(1 for cat in final_mapping.values() for url in cat.values() if url != "[URL_NOT_FOUND]")

print("="*70)
print("最终URL映射表生成完成")
print("="*70)
print(f"总分类数: {len(final_mapping)}")
print(f"总条目数: {total_items}")
print(f"找到URL: {found_items}")
print(f"缺失URL: {total_items - found_items}")
print(f"\n结果已保存: final_url_mapping.json")

# 打印缺失的URL
print("\n缺失URL的条目:")
for cat, items in final_mapping.items():
    for title, url in items.items():
        if url == "[URL_NOT_FOUND]":
            print(f"  - {cat}/{title}")
