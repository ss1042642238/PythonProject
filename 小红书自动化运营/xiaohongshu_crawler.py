"""
小红书爬虫核心模块 - 职场成长赛道
参考微博爬虫架构设计
"""
import requests
import time
import random
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from utils.logger import log
from utils.cookie_pool import cookie_pool
from utils.proxy_pool import proxy_pool
from config import CRAWLER_CONFIG, TRACK_INFO


class XiaohongshuCrawler:
    """小红书爬虫核心类"""

    def __init__(self):
        """初始化爬虫"""
        self.base_url = CRAWLER_CONFIG['base_url']
        self.headers = CRAWLER_CONFIG['headers'].copy()
        self.session = requests.Session()
        self.session.headers.update(self.headers)

        # 配置参数
        self.request_delay = CRAWLER_CONFIG['request_delay']
        self.retry_times = CRAWLER_CONFIG['retry_times']
        self.max_pages = CRAWLER_CONFIG['max_pages']
        self.page_size = CRAWLER_CONFIG['page_size']

        # 数据存储
        self.crawled_data = []

        # 爆款阈值
        self.hot_threshold = CRAWLER_CONFIG['hot_threshold']
        self.recent_days = CRAWLER_CONFIG['recent_days']

        log.info("小红书爬虫初始化完成")

    def set_cookie(self, cookie: str = None):
        """设置Cookie"""
        if not cookie:
            cookie = cookie_pool.get_cookie()

        if cookie:
            self.headers['Cookie'] = cookie
            self.session.headers.update({'Cookie': cookie})
            log.info("Cookie已设置")
        else:
            log.warning("未设置Cookie,可能影响抓取效果")

    def _random_delay(self):
        """随机延时"""
        min_delay, max_delay = self.request_delay
        delay = random.uniform(min_delay, max_delay)
        time.sleep(delay)

    def _make_request(self, url: str, params: dict = None,
                      retry: int = 0) -> Optional[dict]:
        """
        发送HTTP请求(带重试机制)
        """
        try:
            # 获取代理
            proxy = proxy_pool.get_proxy()

            response = self.session.get(
                url,
                params=params,
                proxies=proxy,
                timeout=30
            )

            # 记录代理使用情况
            if proxy and response.status_code == 200:
                proxy_pool.mark_success(proxy['http'])

            response.raise_for_status()

            data = response.json()

            # 检查是否成功
            if data.get('success', False) or data.get('code', 0) == 0:
                return data
            else:
                log.warning(f"请求返回错误: {data}")
                return None

        except requests.exceptions.RequestException as e:
            log.error(f"请求失败(重试 {retry}/{self.retry_times}): {e}")

            # 标记代理错误
            proxy = proxy_pool.get_proxy()
            if proxy:
                proxy_pool.mark_error(proxy['http'])

            # 重试
            if retry < self.retry_times:
                time.sleep(2)
                return self._make_request(url, params, retry + 1)

            return None

    def search_notes(self, keyword: str, page: int = 1,
                    sort_type: str = 'general') -> Optional[List[Dict]]:
        """
        搜索笔记

        Args:
            keyword: 搜索关键词
            page: 页码
            sort_type: 排序类型 (general: 综合, popularity_ranking: 热门)

        Returns:
            笔记列表
        """
        log.info(f"搜索关键词: {keyword}, 页码: {page}")

        params = {
            'keyword': keyword,
            'page': page,
            'page_size': self.page_size,
            'search_id': self._generate_search_id(),
            'sort': sort_type,
        }

        self._random_delay()

        result = self._make_request(self.base_url, params)

        if result and 'data' in result:
            items = result['data'].get('items', [])
            notes = []

            for item in items:
                if 'note_card' in item:
                    note = self._parse_note_card(item['note_card'], keyword)
                    if note:
                        notes.append(note)

            log.info(f"搜索到 {len(notes)} 条笔记")
            return notes

        return None

    def _generate_search_id(self) -> str:
        """生成搜索ID"""
        return f"{int(time.time() * 1000)}{random.randint(1000, 9999)}"

    def _parse_note_card(self, note_card: dict, keyword: str) -> Optional[Dict]:
        """解析笔记卡片"""
        try:
            note = {
                'note_id': note_card.get('id', ''),
                'title': note_card.get('display_title', ''),
                'type': note_card.get('type', 'normal'),
                'cover': note_card.get('cover', {}).get('url_default', ''),
                'user': {
                    'user_id': note_card.get('user', {}).get('user_id', ''),
                    'nickname': note_card.get('user', {}).get('nickname', ''),
                    'avatar': note_card.get('user', {}).get('avatar', ''),
                },
                'interact_info': {
                    'liked_count': note_card.get('interact_info', {}).get('liked_count', 0),
                    'collected_count': note_card.get('interact_info', {}).get('collected_count', 0),
                    'comment_count': note_card.get('interact_info', {}).get('comment_count', 0),
                    'share_count': note_card.get('interact_info', {}).get('share_count', 0),
                },
                'time': note_card.get('time', 0),
                'keyword': keyword,
            }

            return note

        except Exception as e:
            log.error(f"解析笔记卡片失败: {e}")
            return None

    def get_note_detail(self, note_id: str) -> Optional[Dict]:
        """获取笔记详情"""
        log.info(f"获取笔记详情: {note_id}")

        detail_url = f"https://edith.xiaohongshu.com/api/sns/web/v1/feed"

        params = {
            'source_note_id': note_id,
            'image_formats': 'jpg,webp,avif',
        }

        self._random_delay()

        result = self._make_request(detail_url, params)

        if result and 'data' in result:
            items = result['data'].get('items', [])

            if items and 'note_card' in items[0]:
                note_card = items[0]['note_card']
                return self._parse_note_detail(note_card)

        return None

    def _parse_note_detail(self, note_card: dict) -> Dict:
        """解析笔记详情"""
        try:
            # 提取图片
            images = []
            image_list = note_card.get('image_list', [])
            for img in image_list:
                images.append(img.get('url_default', ''))

            # 提取标题和正文
            title = note_card.get('title', '') or note_card.get('display_title', '')
            desc = note_card.get('desc', '')

            # 提取标签
            tags = []
            tag_list = note_card.get('tag_list', [])
            for tag in tag_list:
                tags.append(tag.get('name', ''))

            # 转换时间
            time_str = note_card.get('time', 0)
            publish_time = datetime.fromtimestamp(time_str / 1000) if time_str else None

            return {
                'note_id': note_card.get('id', ''),
                'title': title,
                'content': desc,
                'images': images,
                'tags': tags,
                'author_id': note_card.get('user', {}).get('user_id', ''),
                'author_name': note_card.get('user', {}).get('nickname', ''),
                'like_count': note_card.get('interact_info', {}).get('liked_count', 0),
                'collect_count': note_card.get('interact_info', {}).get('collected_count', 0),
                'comment_count': note_card.get('interact_info', {}).get('comment_count', 0),
                'share_count': note_card.get('interact_info', {}).get('share_count', 0),
                'publish_time': publish_time,
                'note_type': '图文' if note_card.get('type') == 'normal' else '视频',
                'topic_id': note_card.get('topic_id', ''),
            }

        except Exception as e:
            log.error(f"解析笔记详情失败: {e}")
            return {}

    def is_hot_note(self, note: Dict) -> bool:
        """判断是否为爆款"""
        like_count = note.get('like_count', 0)
        collect_count = note.get('collect_count', 0)

        # 检查是否满足爆款标准
        high = self.hot_threshold['high']
        medium = self.hot_threshold['medium']

        is_hot = (like_count >= high['like']) or (collect_count >= high['collect'])

        return is_hot

    def get_quality_level(self, note: Dict) -> str:
        """获取内容质量等级"""
        like_count = note.get('like_count', 0)
        collect_count = note.get('collect_count', 0)

        if (like_count >= self.hot_threshold['high']['like'] or
            collect_count >= self.hot_threshold['high']['collect']):
            return 'high'
        elif (like_count >= self.hot_threshold['medium']['like'] or
              collect_count >= self.hot_threshold['medium']['collect']):
            return 'medium'
        elif (like_count >= self.hot_threshold['potential']['like'] or
              collect_count >= self.hot_threshold['potential']['collect']):
            return 'potential'
        else:
            return 'low'

    def is_recent_note(self, note: Dict) -> bool:
        """判断是否为近期内容"""
        publish_time = note.get('publish_time')
        if not publish_time:
            return False

        days_diff = (datetime.now() - publish_time).days
        return days_diff <= self.recent_days

    def crawl_hot_notes(self, keyword: str = None,
                        max_count: int = 50) -> List[Dict]:
        """
        抓取爆款内容

        Args:
            keyword: 搜索关键词 (不指定则使用默认关键词)
            max_count: 最大抓取数量

        Returns:
            爆款内容列表
        """
        log.info(f"开始抓取爆款内容,关键词: {keyword or '默认'}")

        # 使用默认关键词
        if not keyword:
            keywords = TRACK_INFO['keywords'][:3]  # 使用前3个关键词
        else:
            keywords = [keyword]

        hot_notes = []
        total_count = 0

        for keyword in keywords:
            log.info(f"抓取关键词: {keyword}")

            for page in range(1, self.max_pages + 1):
                notes = self.search_notes(keyword, page, 'popularity_ranking')

                if not notes:
                    break

                for note in notes:
                    # 获取详情
                    detail = self.get_note_detail(note['note_id'])
                    if not detail:
                        continue

                    # 判断是否为爆款
                    if self.is_hot_note(detail):
                        # 设置质量等级
                        detail['quality_level'] = self.get_quality_level(detail)
                        detail['keyword'] = keyword

                        hot_notes.append(detail)
                        total_count += 1

                        log.info(f"找到爆款: {detail['title'][:30]}... "
                               f"点赞: {detail['like_count']}, 收藏: {detail['collect_count']}")

                        if total_count >= max_count:
                            break

                if total_count >= max_count:
                    break

        log.info(f"共抓取到 {len(hot_notes)} 条爆款内容")
        self.crawled_data = hot_notes

        return hot_notes

    def export_to_excel(self, data: List[Dict], filename: str = None):
        """导出数据到Excel"""
        if not data:
            log.warning("没有数据可导出")
            return

        try:
            import pandas as pd

            df = pd.DataFrame(data)

            # 生成文件名
            if not filename:
                filename = f"小红书爆款内容_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

            filepath = BASE_DIR / 'data' / 'exports' / filename
            filepath.parent.mkdir(parents=True, exist_ok=True)

            df.to_excel(filepath, index=False, engine='openpyxl')
            log.info(f"数据已导出到: {filepath}")

        except ImportError:
            log.error("未安装pandas或openpyxl,无法导出Excel")
        except Exception as e:
            log.error(f"导出Excel失败: {e}")


# 测试代码
if __name__ == '__main__':
    from pathlib import Path
    BASE_DIR = Path(__file__).parent.parent

    # 创建爬虫实例
    crawler = XiaohongshuCrawler()

    # 设置Cookie (需要用户提供)
    # crawler.set_cookie("your_cookie_here")

    # 抓取爆款内容
    hot_notes = crawler.crawl_hot_notes('面试技巧', max_count=10)

    # 打印结果
    for note in hot_notes:
        print(f"\n标题: {note['title']}")
        print(f"点赞: {note['like_count']}, 收藏: {note['collect_count']}")
        print(f"质量等级: {note['quality_level']}")

    # 导出Excel
    # crawler.export_to_excel(hot_notes)
