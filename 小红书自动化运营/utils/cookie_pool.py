"""
Cookie池管理
"""
import json
import time
from pathlib import Path
from typing import List, Optional
from utils.logger import log
from config import COOKIE_POOL_CONFIG


class CookiePool:
    """Cookie池管理类"""

    def __init__(self):
        self.cookies = []
        self.cookie_file = COOKIE_POOL_CONFIG['cookie_file']
        self.load_cookies()

    def load_cookies(self):
        """从文件加载Cookie"""
        try:
            if self.cookie_file.exists():
                with open(self.cookie_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.cookies = data.get('cookies', [])
                log.info(f"加载了 {len(self.cookies)} 个Cookie")
            else:
                self.cookies = []
                self.save_cookies()
                log.warning("Cookie文件不存在,已创建新文件")
        except Exception as e:
            log.error(f"加载Cookie失败: {e}")
            self.cookies = []

    def save_cookies(self):
        """保存Cookie到文件"""
        try:
            self.cookie_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.cookie_file, 'w', encoding='utf-8') as f:
                json.dump({'cookies': self.cookies}, f, ensure_ascii=False, indent=2)
        except Exception as e:
            log.error(f"保存Cookie失败: {e}")

    def add_cookie(self, cookie: str):
        """添加Cookie"""
        if cookie and cookie not in self.cookies:
            self.cookies.append({
                'cookie': cookie,
                'status': 'active',
                'use_count': 0,
                'error_count': 0,
                'last_use_time': None,
                'add_time': time.time()
            })
            self.save_cookies()
            log.info(f"添加新Cookie,当前共 {len(self.cookies)} 个")

    def get_cookie(self) -> Optional[str]:
        """获取可用的Cookie"""
        active_cookies = [c for c in self.cookies if c.get('status') == 'active']

        if not active_cookies:
            log.warning("没有可用的Cookie")
            return None

        # 选择使用次数最少的Cookie
        cookie_info = min(active_cookies, key=lambda x: x.get('use_count', 0))
        cookie_info['use_count'] = cookie_info.get('use_count', 0) + 1
        cookie_info['last_use_time'] = time.time()
        self.save_cookies()

        return cookie_info['cookie']

    def mark_error(self, cookie: str):
        """标记Cookie错误"""
        for c in self.cookies:
            if c['cookie'] == cookie:
                c['error_count'] = c.get('error_count', 0) + 1
                # 错误超过3次则标记为失效
                if c['error_count'] >= 3:
                    c['status'] = 'expired'
                    log.warning(f"Cookie已失效: {cookie[:20]}...")
                self.save_cookies()
                break

    def mark_invalid(self, cookie: str):
        """标记Cookie无效"""
        for c in self.cookies:
            if c['cookie'] == cookie:
                c['status'] = 'invalid'
                self.save_cookies()
                break

    def get_status(self) -> dict:
        """获取Cookie池状态"""
        active = len([c for c in self.cookies if c.get('status') == 'active'])
        expired = len([c for c in self.cookies if c.get('status') == 'expired'])
        invalid = len([c for c in self.cookies if c.get('status') == 'invalid'])

        return {
            'total': len(self.cookies),
            'active': active,
            'expired': expired,
            'invalid': invalid
        }

    def clean_expired(self):
        """清理失效的Cookie"""
        self.cookies = [c for c in self.cookies if c.get('status') != 'invalid']
        self.save_cookies()
        log.info(f"清理后剩余 {len(self.cookies)} 个Cookie")


# 全局Cookie池实例
cookie_pool = CookiePool()
