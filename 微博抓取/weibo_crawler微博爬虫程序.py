"""
微博爬虫程序
功能：抓取微博特定信息，包括文本内容、发布时间、用户信息、点赞数等
特性：反爬机制、数据存储、错误处理
"""

import requests
import time
import random
import csv
import json
import re
from datetime import datetime
from typing import List, Dict, Optional
import warnings
warnings.filterwarnings('ignore')


class WeiboCrawler:
    """微博爬虫核心类"""

    def __init__(self):
        """
        初始化爬虫
        """
        # 基础URL配置
        self.base_url = "https://weibo.com/ajax/statuses/mymblog"
        self.user_url = "https://weibo.com/ajax/profile/info"

        # 请求头配置（模拟浏览器）
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Referer': 'https://weibo.com',
            'Connection': 'keep-alive',
            'Cookie': '',  # 需要用户自己填写Cookie
        }

        # 会话对象（保持连接）
        self.session = requests.Session()
        self.session.headers.update(self.headers)

        # 数据存储
        self.weibo_data = []

        # 配置参数
        self.request_delay = (2, 5)  # 请求延时范围（秒）
        self.retry_times = 3  # 重试次数
        self.max_weibo = 50  # 最多抓取微博数量

    def set_cookie(self, cookie: str):
        """
        设置Cookie（必需）

        Args:
            cookie: 微博Cookie字符串
        """
        self.headers['Cookie'] = cookie
        self.session.headers.update({'Cookie': cookie})
        print("Cookie已设置")

    def set_config(self, delay_range: tuple = (2, 5),
                  retry_times: int = 3,
                  max_weibo: int = 50):
        """
        配置爬虫参数

        Args:
            delay_range: 请求延时范围（最小值, 最大值）
            retry_times: 失败重试次数
            max_weibo: 最多抓取微博数量
        """
        self.request_delay = delay_range
        self.retry_times = retry_times
        self.max_weibo = max_weibo
        print(f"配置已更新: 延时={delay_range}秒, 重试={retry_times}次, 最多={max_weibo}条")

    def _random_delay(self):
        """随机延时，避免触发反爬"""
        min_delay, max_delay = self.request_delay
        delay = random.uniform(min_delay, max_delay)
        print(f"延时 {delay:.2f} 秒...")
        time.sleep(delay)

    def _make_request(self, url: str, params: dict = None,
                      retry: int = 0) -> Optional[dict]:
        """
        发送HTTP请求（带重试机制）

        Args:
            url: 请求URL
            params: 请求参数
            retry: 当前重试次数

        Returns:
            响应JSON数据，失败返回None
        """
        try:
            response = self.session.get(url, params=params, timeout=10)

            # 检查响应状态
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 418:
                print("警告: 被反爬虫拦截！请检查Cookie或增加延时")
                return None
            else:
                print(f"请求失败，状态码: {response.status_code}")
                return None

        except requests.exceptions.Timeout:
            print(f"请求超时（第{retry + 1}次尝试）")
        except requests.exceptions.ConnectionError:
            print(f"连接错误（第{retry + 1}次尝试）")
        except Exception as e:
            print(f"请求异常: {e}")

        # 重试逻辑
        if retry < self.retry_times - 1:
            print(f"正在进行第{retry + 2}次重试...")
            time.sleep(2)  # 重试前等待
            return self._make_request(url, params, retry + 1)
        else:
            print("重试次数用尽，请求失败")
            return None

    def parse_weibo_info(self, weibo_data: dict) -> Dict:
        """
        解析单条微博信息

        Args:
            weibo_data: 原始微博数据

        Returns:
            解析后的微博信息字典
        """
        try:
            # 基础信息
            weibo_id = weibo_data.get('id', '')
            created_at = weibo_data.get('created_at', '')
            text_raw = weibo_data.get('text_raw', '')

            # 清理HTML标签
            text = self._clean_html(text_raw)

            # 用户信息
            user_info = weibo_data.get('user', {})
            user_id = user_info.get('id', '')
            screen_name = user_info.get('screen_name', '')
            user_avatar = user_info.get('avatar_large', '')
            followers_count = user_info.get('followers_count', 0)
            friends_count = user_info.get('friends_count', 0)
            statuses_count = user_info.get('statuses_count', 0)
            verified = user_info.get('verified', False)

            # 互动数据
            attitudes_count = weibo_data.get('attitudes_count', 0)  # 点赞数
            comments_count = weibo_data.get('comments_count', 0)  # 评论数
            reposts_count = weibo_data.get('reposts_count', 0)  # 转发数

            # 来源
            source = weibo_data.get('source', '')
            source_text = self._extract_source(source)

            # 地理位置信息
            geo = weibo_data.get('geo', {})
            location = ''
            if geo and 'coordinates' in geo:
                coords = geo['coordinates']
                location = f"{coords.get('longitude', '')}, {coords.get('latitude', '')}"

            # 图片信息
            pic_urls = weibo_data.get('pic_ids', [])
            pic_count = len(pic_urls)

            # 转发微博
            is_retweet = False
            retweet_text = ''
            if weibo_data.get('retweeted_status'):
                is_retweet = True
                retweet_data = weibo_data.get('retweeted_status', {})
                retweet_text_raw = retweet_data.get('text_raw', '')
                retweet_text = self._clean_html(retweet_text_raw)

            # 构建返回数据
            weibo_info = {
                'weibo_id': str(weibo_id),
                'text': text,
                'created_at': created_at,
                'source': source_text,
                'location': location,

                'user_id': str(user_id),
                'screen_name': screen_name,
                'user_avatar': user_avatar,
                'followers_count': followers_count,
                'friends_count': friends_count,
                'statuses_count': statuses_count,
                'verified': verified,

                'attitudes_count': attitudes_count,
                'comments_count': comments_count,
                'reposts_count': reposts_count,

                'pic_count': pic_count,
                'is_retweet': is_retweet,
                'retweet_text': retweet_text,

                'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }

            return weibo_info

        except Exception as e:
            print(f"解析微博信息失败: {e}")
            return {}

    def _clean_html(self, html_text: str) -> str:
        """
        清理HTML标签，提取纯文本

        Args:
            html_text: 包含HTML的文本

        Returns:
            清理后的纯文本
        """
        # 移除HTML标签
        text = re.sub(r'<[^>]+>', '', html_text)
        # 移除多余空白
        text = re.sub(r'\s+', ' ', text).strip()
        # 处理特殊字符
        text = text.replace('&nbsp;', ' ')
        text = text.replace('&lt;', '<')
        text = text.replace('&gt;', '>')
        text = text.replace('&amp;', '&')
        return text

    def _extract_source(self, source_html: str) -> str:
        """
        提取微博来源

        Args:
            source_html: 来源HTML字符串

        Returns:
            来源文本
        """
        match = re.search(r'>([^<]+)<', source_html)
        return match.group(1) if match else source_html

    def crawl_user_weibos(self, uid: str, page: int = 1) -> List[Dict]:
        """
        抓取指定用户的微博

        Args:
            uid: 用户ID
            page: 页码

        Returns:
            微博数据列表
        """
        print(f"\n开始抓取用户 {uid} 的微博（第{page}页）...")

        # 请求参数
        params = {
            'uid': uid,
            'page': page,
            'feature': '0',
        }

        # 发送请求
        data = self._make_request(self.base_url, params)

        if not data or 'data' not in data:
            print("未获取到数据")
            return []

        weibo_list = data['data'].get('list', [])

        # 解析每条微博
        weibos = []
        for weibo_data in weibo_list:
            weibo_info = self.parse_weibo_info(weibo_data)
            if weibo_info:
                weibos.append(weibo_info)
                self.weibo_data.append(weibo_info)
                print(f"  成功抓取: {weibo_info['screen_name']} - {weibo_info['text'][:30]}...")

        print(f"本页共抓取 {len(weibos)} 条微博")
        return weibos

    def crawl_by_keyword(self, keyword: str, page: int = 1) -> List[Dict]:
        """
        通过关键词搜索微博

        Args:
            keyword: 搜索关键词
            page: 页码

        Returns:
            微博数据列表
        """
        print(f"\n开始搜索关键词: {keyword}（第{page}页）...")

        # 搜索API（需要根据实际API调整）
        search_url = "https://weibo.com/ajax/side/search"
        params = {
            'q': keyword,
            'page': page,
        }

        data = self._make_request(search_url, params)

        if not data:
            return []

        # 解析搜索结果（根据实际返回格式调整）
        weibo_list = data.get('data', []) if 'data' in data else []

        weibos = []
        for weibo_data in weibo_list:
            weibo_info = self.parse_weibo_info(weibo_data)
            if weibo_info:
                weibos.append(weibo_info)
                self.weibo_data.append(weibo_info)

        print(f"本页共抓取 {len(weibos)} 条微博")
        return weibos

    def crawl_all(self, uid: str, max_pages: int = 5):
        """
        抓取用户所有微博（多页）

        Args:
            uid: 用户ID
            max_pages: 最多抓取页数
        """
        print(f"\n开始批量抓取用户微博，最多 {max_pages} 页...")

        total_count = 0
        for page in range(1, max_pages + 1):
            # 检查是否已达到最大数量
            if len(self.weibo_data) >= self.max_weibo:
                print(f"已达到最大抓取数量 {self.max_weibo}")
                break

            # 抓取当前页
            weibos = self.crawl_user_weibos(uid, page)
            total_count += len(weibos)

            # 如果没有数据，说明已到最后一页
            if not weibos:
                print("已到最后一页，停止抓取")
                break

            # 延时
            if page < max_pages:
                self._random_delay()

        print(f"\n抓取完成！共获取 {total_count} 条微博")
        return self.weibo_data

    def save_to_csv(self, filename: str = None):
        """
        保存数据到CSV文件

        Args:
            filename: 文件名，默认自动生成
        """
        if not self.weibo_data:
            print("没有数据可保存")
            return

        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"weibo_data_{timestamp}.csv"

        try:
            # 定义CSV列名
            fieldnames = [
                'weibo_id', 'text', 'created_at', 'source', 'location',
                'user_id', 'screen_name', 'followers_count', 'friends_count',
                'statuses_count', 'verified', 'attitudes_count', 'comments_count',
                'reposts_count', 'pic_count', 'is_retweet', 'crawl_time'
            ]

            # 写入CSV
            with open(filename, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for weibo in self.weibo_data:
                    # 只写入fieldnames中定义的字段
                    row = {k: weibo.get(k, '') for k in fieldnames}
                    writer.writerow(row)

            print(f"\n数据已保存到CSV: {filename}")
            print(f"共保存 {len(self.weibo_data)} 条记录")

        except Exception as e:
            print(f"保存CSV失败: {e}")

    def save_to_json(self, filename: str = None, indent: int = 2):
        """
        保存数据到JSON文件

        Args:
            filename: 文件名，默认自动生成
            indent: JSON缩进空格数
        """
        if not self.weibo_data:
            print("没有数据可保存")
            return

        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"weibo_data_{timestamp}.json"

        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.weibo_data, f, ensure_ascii=False, indent=indent)

            print(f"\n数据已保存到JSON: {filename}")
            print(f"共保存 {len(self.weibo_data)} 条记录")

        except Exception as e:
            print(f"保存JSON失败: {e}")

    def get_statistics(self):
        """
        获取数据统计信息

        Returns:
            统计信息字典
        """
        if not self.weibo_data:
            return {}

        total = len(self.weibo_data)
        total_attitudes = sum(w.get('attitudes_count', 0) for w in self.weibo_data)
        total_comments = sum(w.get('comments_count', 0) for w in self.weibo_data)
        total_reposts = sum(w.get('reposts_count', 0) for w in self.weibo_data)

        avg_attitudes = total_attitudes / total if total > 0 else 0
        avg_comments = total_comments / total if total > 0 else 0
        avg_reposts = total_reposts / total if total > 0 else 0

        retweet_count = sum(1 for w in self.weibo_data if w.get('is_retweet'))

        stats = {
            'total_weibos': total,
            'total_attitudes': total_attitudes,
            'total_comments': total_comments,
            'total_reposts': total_reposts,
            'avg_attitudes': round(avg_attitudes, 2),
            'avg_comments': round(avg_comments, 2),
            'avg_reposts': round(avg_reposts, 2),
            'retweet_count': retweet_count,
            'retweet_rate': f"{retweet_count/total*100:.2f}%" if total > 0 else "0%"
        }

        return stats

    def print_statistics(self):
        """打印统计信息"""
        stats = self.get_statistics()
        if not stats:
            print("没有统计数据")
            return

        print("\n" + "="*60)
        print("数据统计".center(60))
        print("="*60)
        print(f"微博总数: {stats['total_weibos']}")
        print(f"总点赞数: {stats['total_attitudes']:,}")
        print(f"总评论数: {stats['total_comments']:,}")
        print(f"总转发数: {stats['total_reposts']:,}")
        print(f"平均点赞: {stats['avg_attitudes']}")
        print(f"平均评论: {stats['avg_comments']}")
        print(f"平均转发: {stats['avg_reposts']}")
        print(f"转发微博数: {stats['retweet_count']}")
        print(f"转发率: {stats['retweet_rate']}")
        print("="*60)

    def clear_data(self):
        """清空已抓取的数据"""
        self.weibo_data = []
        print("数据已清空")


class WeiboCrawlerAdvanced(WeiboCrawler):
    """高级微博爬虫（带更多功能）"""

    def __init__(self):
        super().__init__()
        self.proxies = {}  # 代理池

    def set_proxy(self, proxy_url: str):
        """
        设置代理

        Args:
            proxy_url: 代理URL，格式: http://ip:port
        """
        self.proxies = {
            'http': proxy_url,
            'https': proxy_url
        }
        self.session.proxies.update(self.proxies)
        print(f"代理已设置: {proxy_url}")

    def crawl_with_retry(self, func, *args, **kwargs):
        """
        带自动重试的抓取方法

        Args:
            func: 抓取函数
            *args: 位置参数
            **kwargs: 关键字参数

        Returns:
            抓取结果
        """
        for attempt in range(self.retry_times):
            try:
                result = func(*args, **kwargs)
                if result:
                    return result
            except Exception as e:
                print(f"抓取失败（第{attempt + 1}次尝试）: {e}")
                if attempt < self.retry_times - 1:
                    time.sleep(3)

        print("所有尝试均失败")
        return None


def get_cookie_guide():
    """
    获取Cookie获取指南
    """
    guide = """
================================================================================
                        微博Cookie获取指南
================================================================================

方法一：浏览器获取（推荐）
1. 打开浏览器，访问 weibo.com 并登录
2. 按F12打开开发者工具
3. 切换到"Network"（网络）标签
4. 刷新页面，找到任意请求
5. 在请求头中找到"Cookie"字段，复制其值

方法二：使用浏览器插件
1. 安装"EditThisCookie"或"Cookie-Editor"插件
2. 登录微博后，点击插件图标
3. 点击"Export"，复制Cookie字符串

注意事项：
- Cookie有时效性，过期后需要重新获取
- 不要分享Cookie，保护隐私安全
- 建议使用小号进行测试，避免主号被封

================================================================================
    """
    print(guide)


def demo_basic_usage():
    """基础使用示例"""
    print("="*70)
    print("微博爬虫 - 基础使用示例")
    print("="*70)

    # 创建爬虫实例
    crawler = WeiboCrawler()

    # 配置参数
    crawler.set_config(delay_range=(3, 6), retry_times=3, max_weibo=20)

    # 设置Cookie（必需！）
    print("\n提示：在使用前需要设置Cookie")
    get_cookie_guide()

    # 取消注释以下代码并填写Cookie后使用
    """
    # 示例Cookie（请替换为您的真实Cookie）
    cookie = "SUB=_2A25..."  # 这里填写您的Cookie
    crawler.set_cookie(cookie)

    # 抓取指定用户的微博
    uid = "1234567890"  # 替换为目标用户ID
    crawler.crawl_all(uid, max_pages=3)

    # 打印统计信息
    crawler.print_statistics()

    # 保存数据
    crawler.save_to_csv()
    crawler.save_to_json()
    """

    print("\n请按照上面的指南获取Cookie，然后取消注释代码使用")


def demo_advanced_usage():
    """高级使用示例"""
    print("\n" + "="*70)
    print("微博爬虫 - 高级使用示例")
    print("="*70)

    # 创建高级爬虫实例
    crawler = WeiboCrawlerAdvanced()

    # 设置代理（可选）
    # crawler.set_proxy("http://127.0.0.1:7890")

    # 配置参数
    crawler.set_config(delay_range=(2, 5), retry_times=5, max_weibo=100)

    # 设置Cookie
    # cookie = "YOUR_COOKIE_HERE"
    # crawler.set_cookie(cookie)

    # 批量抓取多个用户
    """
    user_list = ["uid1", "uid2", "uid3"]  # 替换为实际用户ID
    for uid in user_list:
        print(f"\n开始抓取用户: {uid}")
        crawler.clear_data()  # 清空之前的数据
        crawler.crawl_all(uid, max_pages=5)

        # 为每个用户单独保存
        crawler.save_to_csv(f"weibo_{uid}.csv")
        crawler.print_statistics()

        # 用户间延时
        time.sleep(random.randint(5, 10))
    """

    print("\n请取消注释代码并配置后使用")


def main():
    """主函数"""
    print("="*70)
    print("微博爬虫程序 v1.0".center(70))
    print("="*70)
    print("\n功能说明：")
    print("- 抓取微博文本内容、发布时间、用户信息")
    print("- 提取点赞数、评论数、转发数等互动数据")
    print("- 支持反爬机制（随机延时、请求重试）")
    print("- 支持数据导出（CSV/JSON格式）")
    print("="*70)

    # 显示使用示例
    demo_basic_usage()
    demo_advanced_usage()

    print("\n" + "="*70)
    print("使用提示：")
    print("="*70)
    print("1. 首先获取微博Cookie（参考上面的指南）")
    print("2. 取消注释示例代码中的相关部分")
    print("3. 填写Cookie和目标用户ID")
    print("4. 运行程序开始抓取")
    print("5. 数据将自动保存为CSV和JSON文件")
    print("="*70)


if __name__ == "__main__":
    main()
