"""
将层级URL映射转换为扁平格式用于抓取
"""
import json

# 读取完整映射
with open('url_mapping_complete.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 转换为扁平格式
flat_urls = {}
for category, items in data.items():
    for title, url in items.items():
        key = f"{category}/{title}"
        flat_urls[key] = url

# 保存扁平格式
with open('url_mapping_flat.json', 'w', encoding='utf-8') as f:
    json.dump(flat_urls, f, ensure_ascii=False, indent=2)

# 打印统计
print(f"Total URLs: {len(flat_urls)}")
print("\nFirst 10 URLs:")
for i, (k, v) in enumerate(list(flat_urls.items())[:10], 1):
    print(f"{i}. {k}")
    print(f"   {v}")
