import sys
sys.path.insert(0, r'D:\Users\10426\PycharmProjects\PythonProject\小红书自动化运营')

print("=" * 60)
print("测试内容改写功能")
print("=" * 60)

from xiaohongshu_simple_crawler import XiaohongshuSimpleCrawler
from content_rewriter import ContentRewriter

# 1. 抓取数据
print("\n[1] 抓取数据...")
crawler = XiaohongshuSimpleCrawler()
notes = crawler.search_notes("面试技巧", pages=1)
print(f"获取 {len(notes)} 条笔记")

# 2. 测试内容改写
print("\n[2] 测试内容改写...")
rewriter = ContentRewriter()

if notes:
    note = notes[0]
    print(f"\n原文标题: {note['title']}")
    
    print("\n--- 改写标题 (5个版本) ---")
    for i in range(5):
        new_title = rewriter.rewrite_title(note['title'])
        print(f"{i+1}. {new_title}")
    
    print("\n--- 生成完整笔记 ---")
    # 添加 content 字段
    note['content'] = f"今天分享面试技巧，点赞收藏慢慢看！"
    full_note = rewriter.generate_full_note(note)
    print(f"标题: {full_note.get('title', '')}")
    print(f"标签: {full_note.get('tags', [])}")
    print(f"内容预览:\n{full_note.get('content', '')[:200]}...")

print("\n测试完成!")
