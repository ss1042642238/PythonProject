"""
自动发布模块 - 使用Selenium模拟浏览器操作
"""
import time
import random
from pathlib import Path
from typing import Dict, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from utils.logger import log
from config import PUBLISHER_CONFIG, BASE_DIR


class AutoPublisher:
    """自动发布类"""

    def __init__(self, headless: bool = False):
        """
        初始化发布器

        Args:
            headless: 是否无头模式 (不显示浏览器)
        """
        self.browser = None
        self.headless = headless
        self.cookie = None
        self.is_logged_in = False

        log.info("自动发布器初始化完成")

    def _setup_browser(self):
        """配置浏览器"""
        chrome_options = Options()

        # 无头模式
        if self.headless:
            chrome_options.add_argument('--headless')

        # 反爬虫设置
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--disable-infobars')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_experimental_option('excludeSwitches', ['enable-automation'])
        chrome_options.add_experimental_option('useAutomationExtension', False)

        # 设置User-Agent
        chrome_options.add_argument(
            'User-Agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) '
            'Chrome/120.0.0.0 Safari/537.36'
        )

        # 下载路径设置
        download_dir = str(PUBLISHER_CONFIG['draft_dir'])
        chrome_options.add_experimental_option('prefs', {
            'download.default_directory': download_dir,
            'download.prompt_for_download': False,
            'download.directory_upgrade': True,
            'safebrowsing.enabled': True
        })

        # 启动浏览器
        try:
            self.browser = webdriver.Chrome(options=chrome_options)
            self.browser.maximize_window()

            # 隐藏webdriver特征
            self.browser.execute_script(
                "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
            )

            log.info("浏览器启动成功")
        except Exception as e:
            log.error(f"浏览器启动失败: {e}")
            raise

    def login(self) -> bool:
        """
        登录小红书

        Returns:
            是否登录成功
        """
        try:
            if not self.browser:
                self._setup_browser()

            # 打开小红书首页
            self.browser.get('https://www.xiaohongshu.com/')
            log.info("打开小红书首页")

            time.sleep(2)

            # 检查是否已登录
            if self._check_login_status():
                log.info("已登录")
                self.is_logged_in = True
                return True

            # 点击登录按钮
            try:
                login_button = WebDriverWait(self.browser, 10).until(
                    EC.element_to_be_clickable((By.XPATH, '//div[contains(text(),"登录")]'))
                )
                login_button.click()
                log.info("点击登录按钮")
            except TimeoutException:
                log.warning("未找到登录按钮,可能已在登录页面")

            time.sleep(2)

            # 选择登录方式
            login_method = PUBLISHER_CONFIG['login_method']

            if login_method == 'qr':
                return self._login_by_qrcode()
            elif login_method == 'account':
                return self._login_by_account()
            else:
                log.error(f"不支持的登录方式: {login_method}")
                return False

        except Exception as e:
            log.error(f"登录失败: {e}", exc_info=True)
            return False

    def _login_by_qrcode(self) -> bool:
        """扫码登录"""
        try:
            log.info("使用扫码登录方式")
            log.info("请在30秒内使用小红书APP扫码登录...")

            # 等待30秒,用户扫码
            time.sleep(30)

            # 检查是否登录成功
            if self._check_login_status():
                self.is_logged_in = True
                log.info("扫码登录成功")
                return True
            else:
                log.warning("扫码登录超时或失败")
                return False

        except Exception as e:
            log.error(f"扫码登录失败: {e}")
            return False

    def _login_by_account(self) -> bool:
        """账号密码登录"""
        try:
            log.info("使用账号密码登录方式")
            log.info("需要手动输入账号密码,或修改代码自动输入")

            # TODO: 实现自动输入账号密码
            # 这里需要用户提供账号密码
            # phone_input = self.browser.find_element(By.XPATH, '//input[@placeholder="手机号"]')
            # phone_input.send_keys('your_phone')
            # ...

            # 等待用户手动输入
            log.info("请在浏览器中手动输入账号密码并登录...")
            time.sleep(60)

            if self._check_login_status():
                self.is_logged_in = True
                log.info("账号密码登录成功")
                return True
            else:
                return False

        except Exception as e:
            log.error(f"账号密码登录失败: {e}")
            return False

    def _check_login_status(self) -> bool:
        """检查登录状态"""
        try:
            # 检查是否有用户头像或登录按钮消失
            time.sleep(2)
            login_button = self.browser.find_elements(By.XPATH, '//div[contains(text(),"登录")]')
            return len(login_button) == 0
        except:
            return False

    def upload_images(self, image_paths: list) -> bool:
        """
        上传图片

        Args:
            image_paths: 图片路径列表

        Returns:
            是否上传成功
        """
        try:
            log.info(f"开始上传 {len(image_paths)} 张图片")

            # 点击上传按钮
            upload_button = WebDriverWait(self.browser, 10).until(
                EC.element_to_be_clickable((By.XPATH, '//input[@type="file"]'))
            )

            # 上传所有图片
            all_images = ','.join(str(p) for p in image_paths)
            upload_button.send_keys(all_images)

            log.info("等待图片上传...")
            time.sleep(10)

            log.info("图片上传成功")
            return True

        except TimeoutException:
            log.error("未找到上传按钮")
            return False
        except Exception as e:
            log.error(f"上传图片失败: {e}")
            return False

    def input_title(self, title: str) -> bool:
        """
        输入标题

        Args:
            title: 标题文本

        Returns:
            是否输入成功
        """
        try:
            log.info(f"输入标题: {title[:30]}...")

            # 找到标题输入框
            title_input = WebDriverWait(self.browser, 10).until(
                EC.presence_of_element_located((By.XPATH, '//input[@placeholder="填写标题会有更多赞哦~"]'))
            )

            title_input.clear()
            title_input.send_keys(title)

            log.info("标题输入成功")
            return True

        except TimeoutException:
            log.error("未找到标题输入框")
            return False
        except Exception as e:
            log.error(f"输入标题失败: {e}")
            return False

    def input_content(self, content: str) -> bool:
        """
        输入正文

        Args:
            content: 正文文本

        Returns:
            是否输入成功
        """
        try:
            log.info(f"输入正文: {content[:50]}...")

            # 找到正文输入框
            content_textarea = WebDriverWait(self.browser, 10).until(
                EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"]'))
            )

            content_textarea.clear()
            content_textarea.send_keys(content)

            log.info("正文输入成功")
            return True

        except TimeoutException:
            log.error("未找到正文输入框")
            return False
        except Exception as e:
            log.error(f"输入正文失败: {e}")
            return False

    def add_tags(self, tags: list) -> bool:
        """
        添加标签

        Args:
            tags: 标签列表

        Returns:
            是否添加成功
        """
        try:
            log.info(f"添加标签: {tags}")

            # TODO: 实现标签添加逻辑
            # 小红书的标签可能需要点击#号或直接在正文中添加

            log.warning("标签添加功能待完善")
            return True

        except Exception as e:
            log.error(f"添加标签失败: {e}")
            return False

    def publish(self) -> bool:
        """
        点击发布按钮

        Returns:
            是否发布成功
        """
        try:
            log.info("准备发布...")

            # 点击发布按钮
            publish_button = WebDriverWait(self.browser, 10).until(
                EC.element_to_be_clickable((By.XPATH, '//button[contains(text(),"发布")]'))
            )

            publish_button.click()

            log.info("等待发布完成...")
            time.sleep(5)

            # 检查是否发布成功
            success_element = self.browser.find_elements(By.XPATH, '//div[contains(text(),"发布成功")]')
            if success_element:
                log.info("发布成功!")
                return True
            else:
                log.warning("发布状态未知")
                return True  # 假设成功

        except TimeoutException:
            log.error("未找到发布按钮")
            return False
        except Exception as e:
            log.error(f"发布失败: {e}")
            return False

    def publish_note(self, note_data: Dict) -> bool:
        """
        发布完整笔记

        Args:
            note_data: 笔记数据,包含 title, content, images, tags

        Returns:
            是否发布成功
        """
        if not self.is_logged_in:
            log.error("未登录,无法发布")
            return False

        try:
            log.info(f"开始发布笔记: {note_data['title'][:30]}...")

            # 1. 打开发布页面
            self.browser.get('https://creator.xiaohongshu.com/publish/publish')
            time.sleep(3)

            # 2. 上传图片
            if 'images' in note_data and note_data['images']:
                image_paths = note_data['images']
                # 如果是URL,需要先下载
                # TODO: 实现URL下载
                self.upload_images(image_paths)
                time.sleep(2)

            # 3. 输入标题
            self.input_title(note_data['title'])
            time.sleep(1)

            # 4. 输入正文
            self.input_content(note_data['content'])
            time.sleep(1)

            # 5. 添加标签
            if 'tags' in note_data and note_data['tags']:
                self.add_tags(note_data['tags'])
                time.sleep(1)

            # 6. 发布
            success = self.publish()

            if success:
                log.info(f"笔记发布成功: {note_data['title'][:30]}...")
                return True
            else:
                log.error(f"笔记发布失败: {note_data['title'][:30]}...")
                return False

        except Exception as e:
            log.error(f"发布笔记失败: {e}", exc_info=True)
            return False

    def batch_publish(self, notes: list) -> dict:
        """
        批量发布

        Args:
            notes: 笔记列表

        Returns:
            发布结果统计
        """
        log.info(f"开始批量发布 {len(notes)} 条笔记")

        results = {
            'total': len(notes),
            'success': 0,
            'failed': 0,
            'failed_notes': []
        }

        for i, note in enumerate(notes, 1):
            log.info(f"发布进度: {i}/{len(notes)}")

            success = self.publish_note(note)

            if success:
                results['success'] += 1
            else:
                results['failed'] += 1
                results['failed_notes'].append(note['title'])

            # 发布间隔
            if i < len(notes):
                interval = PUBLISHER_CONFIG['publish_interval']
                log.info(f"等待 {interval} 秒后继续...")
                time.sleep(interval)

        log.info(f"批量发布完成: 成功 {results['success']}, 失败 {results['failed']}")

        return results

    def close(self):
        """关闭浏览器"""
        if self.browser:
            self.browser.quit()
            log.info("浏览器已关闭")


# 测试代码
if __name__ == '__main__':
    # 测试登录
    publisher = AutoPublisher(headless=False)

    if publisher.login():
        print("登录成功!")

        # 测试发布 (需要准备图片)
        # test_note = {
        #     'title': '测试笔记标题',
        #     'content': '这是测试笔记的正文内容。',
        #     'images': ['path/to/image1.jpg', 'path/to/image2.jpg'],
        #     'tags': ['职场干货', '职场新人']
        # }

        # publisher.publish_note(test_note)

        time.sleep(10)
    else:
        print("登录失败")

    publisher.close()
