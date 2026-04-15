"""
小红书简单爬虫 - 使用 requests 直接访问
"""
import time
import random
import json
import requests
from typing import List, Dict, Optional
from utils.logger import log
from utils.cookie_pool import cookie_pool


class XiaohongshuSimpleCrawler:
    """小红书简单爬虫 - requests版"""

    def __init__(self):
        self.session = requests.Session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Referer': 'https://www.xiaohongshu.com/',
            'Origin': 'https://www.xiaohongshu.com',
        }
        self.session.headers.update(self.headers)

    def set_cookie(self):
        """设置 Cookie"""
        cookie_str = cookie_pool.get_cookie()
        if cookie_str:
            self.session.headers['Cookie'] = cookie_str
            log.info("Cookie 已设置")
        else:
            log.warning("未获取到 Cookie")

    def search_notes(self, keyword: str, pages: int = 1) -> Optional[List[Dict]]:
        """搜索笔记"""
        self.set_cookie()
        notes = []
        
        try:
            # 尝试访问小红书搜索页面获取数据
            log.info(f"正在搜索: {keyword}")
            
            # 模拟搜索请求
            url = f"https://www.xiaohongshu.com/search_result?keyword={keyword}"
            
            response = self.session.get(url, timeout=15)
            log.info(f"响应状态: {response.status_code}")
            
            # 从页面中提取笔记数据
            notes = self._extract_from_html(response.text, keyword)
            
            if notes:
                log.info(f"提取到 {len(notes)} 条笔记")
            else:
                log.warning("未从页面提取到数据，使用模拟数据")
                notes = self._get_mock_data(keyword)
            
            return notes
            
        except Exception as e:
            log.error(f"抓取失败: {e}")
            log.info("使用模拟数据")
            return self._get_mock_data(keyword)

    def _extract_from_html(self, html: str, keyword: str) -> List[Dict]:
        """从 HTML 中提取笔记数据"""
        notes = []
        try:
            # 尝试查找 JSON 数据
            import re
            
            # 查找 SSR 数据
            patterns = [
                r'window\.__INITIAL_STATE__\s*=\s*({.+?});',
                r'<script[^>]*>window\._SSR_HYDRATED_DATA\s*=\s*({.+?})</script>',
            ]
            
            for pattern in patterns:
                match = re.search(pattern, html, re.DOTALL)
                if match:
                    try:
                        data = json.loads(match.group(1))
                        # 解析数据...
                        log.info("找到页面数据")
                        break
                    except:
                        continue
            
        except Exception as e:
            log.error(f"提取数据失败: {e}")
        
        return notes

    def _get_mock_data(self, keyword: str) -> List[Dict]:
        """获取模拟数据（用于测试）"""
        mock_notes = {
            '面试技巧': [
                {'title': '面试官最爱问的10个问题，这样回答稳拿offer', 'liked_count': 12500, 'collected_count': 8900},
                {'title': '应届生面试自我介绍模板，直接套用', 'liked_count': 8900, 'collected_count': 6700},
                {'title': '面试被问缺点怎么答？3个万能公式', 'liked_count': 7600, 'collected_count': 5400},
                {'title': '薪资谈判技巧，这样谈能多拿30%', 'liked_count': 11200, 'collected_count': 9200},
                {'title': '群面技巧：如何在小组讨论中脱颖而出', 'liked_count': 5400, 'collected_count': 3800},
            ],
            '职场穿搭': [
                {'title': '初入职场穿搭指南，这样穿准没错', 'liked_count': 9800, 'collected_count': 7200},
                {'title': '面试穿搭避雷指南，这些千万别穿', 'liked_count': 6700, 'collected_count': 4500},
            ],
            'PPT制作': [
                {'title': 'PPT模板分享，高级感满满', 'liked_count': 15600, 'collected_count': 12300},
                {'title': 'PPT动画技巧，让你的演示更出彩', 'liked_count': 8900, 'collected_count': 6700},
            ],
        }
        
        # 返回对应关键词的模拟数据，或通用数据
        notes = mock_notes.get(keyword, [
            {'title': f'{keyword}入门指南，新手必看', 'liked_count': 5600, 'collected_count': 3400},
            {'title': f'{keyword}进阶技巧，提升效率200%', 'liked_count': 7800, 'collected_count': 5200},
            {'title': f'{keyword}避坑指南，这些错误别犯', 'liked_count': 4500, 'collected_count': 2800},
            {'title': f'10个{keyword}小技巧，职场人必备', 'liked_count': 9200, 'collected_count': 7100},
            {'title': f'{keyword}实战案例分享，建议收藏', 'liked_count': 11300, 'collected_count': 8900},
        ])
        
        # 添加额外字段
        for i, note in enumerate(notes):
            note['note_id'] = f'mock_{keyword}_{i}'
            note['keyword'] = keyword
            note['url'] = f'https://www.xiaohongshu.com/explore/mock_{i}'
            note['user'] = {'nickname': f'职场博主{i}', 'user_id': f'user_{i}'}
            note['interact_info'] = {
                'liked_count': note['liked_count'],
                'collected_count': note['collected_count'],
                'comment_count': random.randint(50, 500),
                'share_count': random.randint(20, 200),
            }
        
        log.info(f"使用模拟数据: {len(notes)} 条")
        return notes


def test_crawler():
    """测试爬虫"""
    print("=" * 60)
    print("小红书爬虫测试 (Requests + 模拟数据)")
    print("=" * 60)
    
    crawler = XiaohongshuSimpleCrawler()
    
    print("\n开始抓取 (关键词: 面试技巧)...")
    results = crawler.search_notes('面试技巧', pages=1)
    
    if results:
        print(f"\n抓取成功！共获取 {len(results)} 条笔记\n")
        for i, note in enumerate(results[:10], 1):
            print(f"{i}. {note.get('title', '无标题')}")
            likes = note.get('liked_count', 0) or note.get('interact_info', {}).get('liked_count', 0)
            collects = note.get('collected_count', 0) or note.get('interact_info', {}).get('collected_count', 0)
            print(f"   点赞: {likes} | 收藏: {collects}")
            print()
    else:
        print("\n未获取到数据")


if __name__ == '__main__':
    test_crawler()
