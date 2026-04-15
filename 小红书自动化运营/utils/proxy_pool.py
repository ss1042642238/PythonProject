"""
代理池管理
"""
import json
import time
from pathlib import Path
from typing import List, Optional
from utils.logger import log
from config import PROXY_POOL_CONFIG


class ProxyPool:
    """代理池管理类"""

    def __init__(self):
        self.proxies = []
        self.proxy_file = PROXY_POOL_CONFIG['proxy_file']
        self.load_proxies()

    def load_proxies(self):
        """从文件加载代理"""
        try:
            if self.proxy_file.exists():
                with open(self.proxy_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.proxies = data.get('proxies', [])
                log.info(f"加载了 {len(self.proxies)} 个代理")
            else:
                self.proxies = []
                self.save_proxies()
                log.warning("代理文件不存在,已创建新文件")
        except Exception as e:
            log.error(f"加载代理失败: {e}")
            self.proxies = []

    def save_proxies(self):
        """保存代理到文件"""
        try:
            self.proxy_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.proxy_file, 'w', encoding='utf-8') as f:
                json.dump({'proxies': self.proxies}, f, ensure_ascii=False, indent=2)
        except Exception as e:
            log.error(f"保存代理失败: {e}")

    def add_proxy(self, proxy_url: str, proxy_type: str = 'http'):
        """添加代理"""
        if proxy_url:
            self.proxies.append({
                'proxy_url': proxy_url,
                'proxy_type': proxy_type,
                'status': 'active',
                'use_count': 0,
                'success_count': 0,
                'last_use_time': None,
                'add_time': time.time()
            })
            self.save_proxies()
            log.info(f"添加新代理: {proxy_url},当前共 {len(self.proxies)} 个")

    def get_proxy(self) -> Optional[dict]:
        """获取可用的代理"""
        active_proxies = [p for p in self.proxies if p.get('status') == 'active']

        if not active_proxies:
            log.warning("没有可用的代理")
            return None

        # 选择成功率最高的代理
        proxy_info = max(active_proxies, key=lambda x: x.get('success_rate', 0))
        proxy_info['use_count'] = proxy_info.get('use_count', 0) + 1
        proxy_info['last_use_time'] = time.time()

        self.save_proxies()

        return {
            'http': proxy_info['proxy_url'],
            'https': proxy_info['proxy_url']
        }

    def mark_success(self, proxy_url: str):
        """标记代理成功"""
        for p in self.proxies:
            if p['proxy_url'] == proxy_url:
                p['success_count'] = p.get('success_count', 0) + 1
                p['success_rate'] = p['success_count'] / max(p['use_count'], 1)
                self.save_proxies()
                break

    def mark_error(self, proxy_url: str):
        """标记代理错误"""
        for p in self.proxies:
            if p['proxy_url'] == proxy_url:
                # 错误超过5次则标记为失效
                if p.get('error_count', 0) >= 5:
                    p['status'] = 'invalid'
                    log.warning(f"代理已失效: {proxy_url}")
                else:
                    p['error_count'] = p.get('error_count', 0) + 1
                    # 重新计算成功率
                    total = p.get('use_count', 0)
                    success = p.get('success_count', 0)
                    p['success_rate'] = success / max(total, 1)
                self.save_proxies()
                break

    def get_status(self) -> dict:
        """获取代理池状态"""
        active = len([p for p in self.proxies if p.get('status') == 'active'])
        invalid = len([p for p in self.proxies if p.get('status') == 'invalid'])

        return {
            'total': len(self.proxies),
            'active': active,
            'invalid': invalid
        }

    def clean_invalid(self):
        """清理失效的代理"""
        self.proxies = [p for p in self.proxies if p.get('status') != 'invalid']
        self.save_proxies()
        log.info(f"清理后剩余 {len(self.proxies)} 个代理")


# 全局代理池实例
proxy_pool = ProxyPool()
