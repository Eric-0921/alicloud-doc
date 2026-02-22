"""
生成最终URL映射报告
"""

import json

with open('final_url_mapping_clean.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

mapping = data['mapping']

# 统计
total_categories = len(mapping)
total_items = 0
found_urls = 0
needs_verification = 0

print("="*80)
print("阿里云百炼帮助文档 - 最终URL映射表")
print("="*80)
print(f"来源: {data['source']}")
print(f"说明: {data['note']}")
print("="*80)

for category, items in mapping.items():
    if items:  # 只显示有内容的分类
        print(f"\n[{category}]")
        for title, url in items.items():
            total_items += 1
            if url == "[NEEDS_VERIFICATION]":
                print(f"  [NEEDS_VERIFY] {title}")
                print(f"      [需要人工验证URL]")
                needs_verification += 1
            else:
                print(f"  [OK] {title}")
                print(f"      {url}")
                found_urls += 1

print("\n" + "="*80)
print("统计汇总")
print("="*80)
print(f"总分类数: {total_categories}")
print(f"总条目数: {total_items}")
print(f"已确认URL: {found_urls}")
print(f"需验证URL: {needs_verification}")
print(f"覆盖率: {found_urls/total_items*100:.1f}%")

# 保存扁平格式
flat_mapping = {}
for category, items in mapping.items():
    for title, url in items.items():
        flat_mapping[f"{category}/{title}"] = url

with open('final_url_flat.json', 'w', encoding='utf-8') as f:
    json.dump(flat_mapping, f, ensure_ascii=False, indent=2)

print(f"\n扁平格式已保存: final_url_flat.json")
