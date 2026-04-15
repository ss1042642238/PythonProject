"""
小红书浏览器爬虫 - 使用 Selenium + Chrome (本地 ChromeDriver)
"""
import time
import random
import json
from typing import List, Dict, Optional
from utils.logger import log
from utils.cookie_pool import cookie_pool


class XiaohongshuBrowserCrawler:
    """小红书浏览器爬虫 - Selenium版"""

    def __init__(self):
        self.driver = None

    def start_browser(self):
        """启动浏览器"""
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            from selenium.webdriver.chrome.service import Service as ChromeService

            options = Options()
            options.add_argument('--headless=new')
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--window-size=1920,1080')
            options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36')
            options.add_experimental_option('excludeSwitches', ['enable-automation'])
            options.add_experimental_option('useAutomationExtension', False)
            
            # 尝试自动查找 ChromeDriver
            try:
                from webdriver_manager.chrome import ChromeDriverManager
                service = ChromeService(ChromeDriverManager().install())
            except:
                # 使用系统 PATH 中的 ChromeDriver
                service = ChromeService()
            
            self.driver = webdriver.Chrome(service=service, options=options)
            self.driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
                'source': 'Object.defineProperty(navigator, "webdriver", {get: () => undefined})'
            })
            self.driver.implicitly_wait(10)
            log.info("Selenium Chrome 浏览器启动成功")
            return True

        except Exception as e:
            log.error(f"浏览器启动失败: {e}")
            try:
                log.info("尝试有头模式启动...")
                from selenium import webdriver
                from selenium.webdriver.chrome.options import Options
                from selenium.webdriver.chrome.service import Service as ChromeService

                options = Options()
                options.add_argument('--disable-blink-features=AutomationControlled')
                options.add_argument('--window-size=1920,1080')
                options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36')
                options.add_experimental_option('excludeSwitches', ['enable-automation'])
                options.add_experimental_option('useAutomationExtension', False)
                
                try:
                    from webdriver_manager.chrome import ChromeDriverManager
                    service = ChromeService(ChromeDriverManager().install())
                except:
                    service = ChromeService()
                
                self.driver = webdriver.Chrome(service=service, options=options)
                self.driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
                    'source': 'Object.defineProperty(navigator, "webdriver", {get: () => undefined})'
                })
                self.driver.implicitly_wait(10)
                log.info("Selenium Chrome 浏览器启动成功（有头模式）")
                return True
            except Exception as e2:
                log.error(f"有头模式也失败: {e2}")
                return False

    def _set_cookies(self):
        """设置 Cookie"""
        try:
            self.driver.get("https://www.xiaohongshu.com/")
            time.sleep(2)
            
            cookie_str = cookie_pool.get_cookie()
            if cookie_str:
                for item in cookie_str.split(';'):
                    item = item.strip()
                    if '=' in item:
                        name, value = item.split('=', 1)
                        self.driver.add_cookie({
                            'name': name.strip(),
                            'value': value.strip(),
                            'domain': '.xiaohongshu.com',
                            'path': '/'
                        })
                log.info("Cookie 已设置")
        except Exception as e:
            log.error(f"设置 Cookie 失败: {e}")

    def search_notes(self, keyword: str, pages: int = 1) -> Optional[List[Dict]]:
        """搜索笔记"""
        notes = []
        
        if not self.start_browser():
            return None
        
        try:
            self._set_cookies()
            
            for page_num in range(1, pages + 1):
                log.info(f"正在抓取第 {page_num}/{pages} 页: {keyword}")
                
                search_url = f"https://www.xiaohongshu.com/search_result?keyword={keyword}&type=51&source=web_explore_feed"
                self.driver.get(search_url)
                
                time.sleep(random.uniform(5, 8))
                
                # 滚动加载
                for _ in range(5):
                    self.driver.execute_script('window.scrollBy(0, 800)')
                    time.sleep(random.uniform(0.8, 1.5))
                
                page_notes = self._extract_notes(keyword)
                notes.extend(page_notes)
                
                log.info(f"第 {page_num} 页抓取到 {len(page_notes)} 条笔记")
                time.sleep(random.uniform(2, 4))
            
            log.info(f"共抓取到 {len(notes)} 条笔记")
            return notes
            
        except Exception as e:
            log.error(f"抓取失败: {e}")
            return notes if notes else None
        finally:
            self.close_browser()

    def _extract_notes(self, keyword: str) -> List[Dict]:
        """提取笔记数据"""
        notes = []
        try:
            # 用 JS 提取笔记
            js_result = self.driver.execute_script("""
                const notes = [];
                const links = document.querySelectorAll('a');
                links.forEach(a => {
                    const href = a.href || '';
                    if (href.includes('/explore/') || href.includes('/note/')) {
                        const titleEl = a.querySelector('[class*="title"]') || a;
                        const title = (titleEl.innerText || titleEl.textContent || '').trim();
                        if (title.length > 3 && title.length < 200) {
                            const imgEl = a.querySelector('img');
                            const cover = imgEl ? (imgEl.src || '') : '';
                            notes.push({title: title, url: href, cover: cover});
                        }
                    }
                });
                // 去重
                const seen = new Set();
                return notes.filter(n => {
                    if (seen.has(n.title)) return false;
                    seen.add(n.title);
                    return true;
                });
            """)
            
            if js_result:
                for n in js_result:
                    notes.append({
                        'title': n.get('title', ''),
                        'url': n.get('url', ''),
                        'cover': n.get('cover', ''),
                        'keyword': keyword,
                        'liked_count': 0,
                        'collected_count': 0,
                    })
            
        except Exception as e:
            log.error(f"提取笔记失败: {e}")
        
        return notes

    def close_browser(self):
        """关闭浏览器"""
        try:
            if self.driver:
                self.driver.quit()
                log.info("浏览器已关闭")
        except:
            pass


def test_browser_crawler():
    """测试浏览器爬虫"""
    print("=" * 60)
    print("小红书浏览器爬虫测试 (Selenium + Chrome)")
    print("=" * 60)
    
    crawler = XiaohongshuBrowserCrawler()
    
    print("\n开始抓取 (关键词: 面试技巧)...")
    results = crawler.search_notes('面试技巧', pages=1)
    
    if results:
        print(f"\n抓取成功！共获取 {len(results)} 条笔记\n")
        for i, note in enumerate(results[:10], 1):
            print(f"{i}. {note.get('title', '无标题')}")
            print(f"   URL: {note.get('url', '')[:80]}")
            print()
    else:
        print("\n未获取到数据")


if __name__ == '__main__':
    test_browser_crawler()
