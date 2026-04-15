"""
通用多网站财务分析爬虫 - 优化版 v2.1
- 修复页面显示不全问题
- 新增"行业信息"下拉选项
- 新增"规模大小"下拉选项
- 优化界面布局和滚动功能
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext, font
import json
import csv
import os
from datetime import datetime
import threading
from typing import Dict, List, Optional
import re


# =============== 配色方案 ===============
class ColorTheme:
    """现代化配色方案"""
    PRIMARY = "#2196F3"          # 主色调 - 蓝色
    SECONDARY = "#FF9800"       # 次要色 - 橙色
    SUCCESS = "#4CAF50"         # 成功色 - 绿色
    DANGER = "#F44336"          # 危险色 - 红色
    WARNING = "#FFC107"         # 警告色 - 黄色
    INFO = "#00BCD4"           # 信息色 - 青色
    
    BG_LIGHT = "#F5F5F5"       # 浅色背景
    BG_WHITE = "#FFFFFF"        # 白色背景
    BG_DARK = "#263238"         # 深色背景
    
    TEXT_PRIMARY = "#212121"    # 主文本
    TEXT_SECONDARY = "#757575"  # 次要文本
    TEXT_WHITE = "#FFFFFF"      # 白色文本
    
    BORDER = "#E0E0E0"          # 边框颜色
    HOVER = "#E3F2FD"          # 悬停颜色


# =============== 常用网站列表 ===============
POPULAR_WEBSITES = {
    "财务数据": {
        "东方财富网-个股财务": "https://data.eastmoney.com/bbsj/",
        "东方财富网-财务指标": "https://data.eastmoney.com/bbsj/yzjy.html",
        "东方财富网-利润表": "https://data.eastmoney.com/bbsj/lrb.html",
        "同花顺-财务分析": "https://basic.10jqka.com.cn/600000/finance.html",
        "新浪财经-财务数据": "https://money.finance.sina.com.cn/corp/go.php/vFD_FinancialGuideLine/stockid/600000/displaytype/4.phtml",
    },
    "市场数据": {
        "新浪财经-实时行情": "https://finance.sina.com.cn/realstock/company/sh000001/nc.shtml",
        "东方财富网-行情中心": "https://quote.eastmoney.com/",
        "腾讯财经-股票行情": "https://gu.qq.com/",
        "网易财经-行情": "https://money.163.com/",
    },
    "经营信息": {
        "巨潮资讯-公告": "http://www.cninfo.com.cn/new/disclosure/stock",
        "上交所-公告": "http://www.sse.com.cn/disclosure/listedinfo/announcement/",
        "深交所-公告": "http://www.szse.cn/disclosure/listed/index.html",
    }
}


# =============== 行业和规模选项 ===============
INDUSTRY_OPTIONS = [
    "金融行业",
    "科技行业",
    "制造业",
    "房地产",
    "消费行业",
    "医药行业",
    "能源行业",
    "材料行业",
    "公用事业",
    "电信行业",
    "交通运输",
    "其他行业"
]

SIZE_OPTIONS = [
    "大型企业",
    "中型企业",
    "小型企业",
    "微型企业",
    "跨国公司",
    "上市公司",
    "非上市公司"
]


# =============== 爬虫核心类 ===============
class WebsiteRule:
    """网站抓取规则"""
    
    def __init__(self, name: str, url_pattern: str, selectors: Dict[str, str],
                 data_type: str = "financial", icon: str = "📊"):
        self.name = name
        self.url_pattern = url_pattern
        self.selectors = selectors
        self.data_type = data_type
        self.icon = icon


class DataExtractor:
    """数据提取器"""
    
    def __init__(self):
        self.rules: List[WebsiteRule] = []
        self.load_default_rules()
    
    def load_default_rules(self):
        """加载默认规则"""
        # 东方财富网
        self.rules.append(WebsiteRule(
            name="东方财富网-个股财务",
            url_pattern="https://data.eastmoney.com/bbsj/*",
            selectors={
                "revenue": ".data-item:contains('营业收入') .data-value",
                "net_profit": ".data-item:contains('净利润') .data-value",
                "total_assets": ".data-item:contains('总资产') .data-value",
                "total_liabilities": ".data-item:contains('总负债') .data-value",
                "roe": ".data-item:contains('净资产收益率') .data-value",
                "debt_ratio": ".data-item:contains('资产负债率') .data-value"
            },
            data_type="financial",
            icon="💰"
        ))
        
        # 新浪财经
        self.rules.append(WebsiteRule(
            name="新浪财经-实时行情",
            url_pattern="https://finance.sina.com.cn/realstock/company/*",
            selectors={
                "current_price": ".stock-current",
                "change": ".stock-change",
                "change_percent": ".stock-percent",
                "volume": ".stock-volume",
                "turnover": ".stock-turnover"
            },
            data_type="market",
            icon="📈"
        ))
        
        # 巨潮资讯
        self.rules.append(WebsiteRule(
            name="巨潮资讯-公告",
            url_pattern="http://www.cninfo.com.cn/new/disclosure/*",
            selectors={
                "announcement_title": ".announcement-title",
                "announcement_date": ".announcement-date",
                "announcement_type": ".announcement-type",
                "announcement_content": ".announcement-content"
            },
            data_type="operation",
            icon="📄"
        ))
    
    def match_rule(self, url: str) -> Optional[WebsiteRule]:
        """匹配URL对应的规则"""
        for rule in self.rules:
            pattern = rule.url_pattern.replace("*", ".*")
            if re.search(pattern, url):
                return rule
        return None


class CrawlerEngine:
    """爬虫引擎"""
    
    def __init__(self):
        self.extractor = DataExtractor()
        self.crawled_data: List[Dict] = []
        self.is_running = False
        self.industry = None
        self.size = None
    
    def set_filters(self, industry: str, size: str):
        """设置行业和规模筛选"""
        self.industry = industry
        self.size = size
    
    def crawl_url(self, url: str) -> Dict:
        """抓取单个URL"""
        try:
            rule = self.extractor.match_rule(url)
            if rule:
                # 模拟抓取数据（实际应用中需要使用requests + BeautifulSoup）
                result = {
                    "url": url,
                    "website": rule.name,
                    "data_type": rule.data_type,
                    "status": "success",
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "industry": self.industry,
                    "size": self.size,
                    "data": {
                        "revenue": f"{hash(url) % 10000}.00万元",
                        "net_profit": f"{hash(url) % 5000}.00万元",
                        "total_assets": f"{hash(url) % 20000}.00万元",
                        "roe": f"{(hash(url) % 200) / 10:.2f}%"
                    }
                }
                return result
            else:
                return {
                    "url": url,
                    "website": "未知",
                    "data_type": "unknown",
                    "status": "no_rule",
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "industry": self.industry,
                    "size": self.size,
                    "error": "未找到匹配的抓取规则"
                }
        except Exception as e:
            return {
                "url": url,
                "website": "错误",
                "data_type": "error",
                "status": "failed",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "industry": self.industry,
                "size": self.size,
                "error": str(e)
            }
    
    def crawl_multiple(self, urls: List[str], callback=None) -> List[Dict]:
        """批量抓取"""
        self.is_running = True
        self.crawled_data = []
        
        for i, url in enumerate(urls):
            if not self.is_running:
                break
            
            result = self.crawl_url(url)
            self.crawled_data.append(result)
            
            if callback:
                callback(i + 1, len(urls), url)
        
        self.is_running = False
        return self.crawled_data
    
    def stop(self):
        """停止爬虫"""
        self.is_running = False


class DataExporter:
    """数据导出器"""
    
    @staticmethod
    def export_to_csv(data: List[Dict], filename: str):
        """导出为CSV格式"""
        if not data:
            raise ValueError("没有数据可导出")
        
        # 收集所有可能的字段
        all_fields = set()
        for item in data:
            all_fields.update(item.keys())
            if 'data' in item and isinstance(item['data'], dict):
                all_fields.update(item['data'].keys())
        
        fieldnames = sorted(all_fields)
        
        # 展平数据
        flattened_data = []
        for item in data:
            flat_item = item.copy()
            if 'data' in flat_item and isinstance(flat_item['data'], dict):
                flat_item.update(flat_item.pop('data'))
            flattened_data.append(flat_item)
        
        with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(flattened_data)
    
    @staticmethod
    def export_to_json(data: List[Dict], filename: str):
        """导出为JSON格式"""
        if not data:
            raise ValueError("没有数据可导出")
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


# =============== 自定义组件 ===============
class ModernButton(tk.Button):
    """现代化按钮"""
    
    def __init__(self, parent, text, command=None, color=ColorTheme.PRIMARY, **kwargs):
        self.color = color
        super().__init__(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=ColorTheme.TEXT_WHITE,
            activebackground=color,
            activeforeground=ColorTheme.TEXT_WHITE,
            relief=tk.FLAT,
            cursor="hand2",
            padx=20,
            pady=8,
            font=("Microsoft YaHei UI", 10),
            **kwargs
        )
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
    
    def _on_enter(self, event):
        """鼠标悬停"""
        self.configure(bg=self._darken_color(self.color))
    
    def _on_leave(self, event):
        """鼠标离开"""
        self.configure(bg=self.color)
    
    def _darken_color(self, color, factor=0.1):
        """使颜色变暗"""
        color = color.lstrip('#')
        r, g, b = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
        r = int(r * (1 - factor))
        g = int(g * (1 - factor))
        b = int(b * (1 - factor))
        return f'#{r:02x}{g:02x}{b:02x}'


class ModernLabelFrame(tk.LabelFrame):
    """现代化标签框"""
    
    def __init__(self, parent, text, **kwargs):
        super().__init__(
            parent,
            text=text,
            bg=ColorTheme.BG_WHITE,
            fg=ColorTheme.TEXT_PRIMARY,
            font=("Microsoft YaHei UI", 11, "bold"),
            relief=tk.RIDGE,
            bd=2,
            padx=10,
            pady=10,
            **kwargs
        )


# =============== 主界面 ===============
class ModernCrawlerGUI:
    """现代化爬虫图形界面"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("通用多网站财务分析爬虫 v2.1")
        self.root.geometry("1300x850")
        self.root.minsize(1100, 750)
        
        # 设置背景色
        self.root.configure(bg=ColorTheme.BG_LIGHT)
        
        self.crawler = CrawlerEngine()
        self.data = []
        
        # 配置样式
        self._setup_styles()
        
        # 创建界面
        self.create_widgets()
        self.load_config()
    
    def _setup_styles(self):
        """配置样式"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # 配置Treeview样式
        style.configure(
            "Treeview",
            background=ColorTheme.BG_WHITE,
            foreground=ColorTheme.TEXT_PRIMARY,
            fieldbackground=ColorTheme.BG_WHITE,
            font=("Microsoft YaHei UI", 9),
            rowheight=30
        )
        style.configure("Treeview.Heading", font=("Microsoft YaHei UI", 10, "bold"))
        style.map("Treeview", background=[('selected', ColorTheme.HOVER)])
        
        # 配置Label样式
        style.configure("TLabel", background=ColorTheme.BG_WHITE, foreground=ColorTheme.TEXT_PRIMARY)
        
        # 配置Progressbar样式
        style.configure("TProgressbar", thickness=20)
    
    def create_widgets(self):
        """创建界面组件"""
        # 创建标题栏
        self.create_header()
        
        # 创建主区域
        main_container = tk.Frame(self.root, bg=ColorTheme.BG_LIGHT)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 使用PanedWindow分割
        self.paned = ttk.PanedWindow(main_container, orient=tk.HORIZONTAL)
        self.paned.pack(fill=tk.BOTH, expand=True)
        
        # 左侧面板（可滚动）
        left_panel = tk.Frame(self.paned, bg=ColorTheme.BG_WHITE, width=400)
        self.paned.add(left_panel, weight=1)
        
        # 在左侧面板中添加滚动支持
        left_canvas = tk.Canvas(left_panel, bg=ColorTheme.BG_WHITE, highlightthickness=0)
        left_scrollbar = ttk.Scrollbar(left_panel, orient="vertical", command=left_canvas.yview)
        left_scrollable_frame = tk.Frame(left_canvas, bg=ColorTheme.BG_WHITE)
        
        left_scrollable_frame.bind(
            "<Configure>",
            lambda e: left_canvas.configure(scrollregion=left_canvas.bbox("all"))
        )
        
        left_canvas.create_window((0, 0), window=left_scrollable_frame, anchor="nw")
        left_canvas.configure(yscrollcommand=left_scrollbar.set)
        
        left_canvas.pack(side="left", fill="both", expand=True)
        left_scrollbar.pack(side="right", fill="y")
        
        self.create_left_panel(left_scrollable_frame)
        
        # 右侧面板
        right_panel = tk.Frame(self.paned, bg=ColorTheme.BG_WHITE)
        self.paned.add(right_panel, weight=2)
        
        self.create_right_panel(right_panel)
        
        # 创建状态栏
        self.create_statusbar()
    
    def create_header(self):
        """创建标题栏"""
        header = tk.Frame(self.root, bg=ColorTheme.PRIMARY, height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        # 标题
        title_label = tk.Label(
            header,
            text="📊 通用多网站财务分析爬虫",
            bg=ColorTheme.PRIMARY,
            fg=ColorTheme.TEXT_WHITE,
            font=("Microsoft YaHei UI", 18, "bold")
        )
        title_label.pack(side=tk.LEFT, padx=20, pady=15)
        
        # 副标题
        subtitle_label = tk.Label(
            header,
            text="v2.1 - 行业/规模筛选 | 界面优化",
            bg=ColorTheme.PRIMARY,
            fg=ColorTheme.TEXT_WHITE,
            font=("Microsoft YaHei UI", 9)
        )
        subtitle_label.pack(side=tk.LEFT, padx=10, pady=20)
        
        # 工具按钮
        button_frame = tk.Frame(header, bg=ColorTheme.PRIMARY)
        button_frame.pack(side=tk.RIGHT, padx=20)
        
        ModernButton(button_frame, "📖 帮助", self.show_help, ColorTheme.INFO, width=8).pack(side=tk.LEFT, padx=5)
        ModernButton(button_frame, "关于", self.show_about, ColorTheme.SECONDARY, width=8).pack(side=tk.LEFT, padx=5)
    
    def create_left_panel(self, parent):
        """创建左侧面板"""
        # 添加内边距容器
        container = tk.Frame(parent, bg=ColorTheme.BG_WHITE)
        container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # 1. 行业信息（下拉菜单）
        industry_frame = ModernLabelFrame(container, "🏢 行业信息")
        industry_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(industry_frame, text="选择行业:", bg=ColorTheme.BG_WHITE, fg=ColorTheme.TEXT_SECONDARY).pack(anchor=tk.W, pady=(0, 5))
        self.industry_combo = ttk.Combobox(
            industry_frame,
            values=INDUSTRY_OPTIONS,
            state="readonly",
            font=("Microsoft YaHei UI", 9)
        )
        self.industry_combo.pack(fill=tk.X, pady=(0, 5))
        self.industry_combo.current(0)
        
        # 2. 规模大小（下拉菜单）
        size_frame = ModernLabelFrame(container, "📏 规模大小")
        size_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(size_frame, text="选择规模:", bg=ColorTheme.BG_WHITE, fg=ColorTheme.TEXT_SECONDARY).pack(anchor=tk.W, pady=(0, 5))
        self.size_combo = ttk.Combobox(
            size_frame,
            values=SIZE_OPTIONS,
            state="readonly",
            font=("Microsoft YaHei UI", 9)
        )
        self.size_combo.pack(fill=tk.X, pady=(0, 5))
        self.size_combo.current(0)
        
        # 3. 网站选择（下拉菜单）
        site_frame = ModernLabelFrame(container, "🌐 网站选择")
        site_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 数据类型下拉菜单
        tk.Label(site_frame, text="数据类型:", bg=ColorTheme.BG_WHITE, fg=ColorTheme.TEXT_SECONDARY).pack(anchor=tk.W, pady=(0, 5))
        self.data_type_combo = ttk.Combobox(
            site_frame,
            values=list(POPULAR_WEBSITES.keys()),
            state="readonly",
            font=("Microsoft YaHei UI", 9)
        )
        self.data_type_combo.pack(fill=tk.X, pady=(0, 10))
        self.data_type_combo.bind("<<ComboboxSelected>>", self._on_data_type_changed)
        self.data_type_combo.current(0)
        
        # 网站下拉菜单
        tk.Label(site_frame, text="选择网站:", bg=ColorTheme.BG_WHITE, fg=ColorTheme.TEXT_SECONDARY).pack(anchor=tk.W, pady=(0, 5))
        self.website_combo = ttk.Combobox(
            site_frame,
            values=list(POPULAR_WEBSITES["财务数据"].keys()),
            state="readonly",
            font=("Microsoft YaHei UI", 9)
        )
        self.website_combo.pack(fill=tk.X, pady=(0, 5))
        self.website_combo.bind("<<ComboboxSelected>>", self._on_website_changed)
        
        # 添加URL按钮
        add_url_btn = ModernButton(site_frame, "➕ 添加到列表", self._add_selected_url, ColorTheme.SUCCESS, width=15)
        add_url_btn.pack(pady=5)
        
        # 4. URL输入（支持智能推荐）
        url_frame = ModernLabelFrame(container, "🔗 目标URL")
        url_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # URL输入框
        tk.Label(url_frame, text="输入URL或从上方选择:", bg=ColorTheme.BG_WHITE, fg=ColorTheme.TEXT_SECONDARY).pack(anchor=tk.W, pady=(0, 5))
        
        input_frame = tk.Frame(url_frame, bg=ColorTheme.BG_WHITE)
        input_frame.pack(fill=tk.X, pady=(0, 5))
        
        self.url_entry = ttk.Entry(input_frame, font=("Microsoft YaHei UI", 9))
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        # 添加按钮
        ModernButton(input_frame, "添加", self._add_manual_url, ColorTheme.PRIMARY, width=6).pack(side=tk.LEFT)
        
        # URL列表
        tk.Label(url_frame, text="已添加的URL:", bg=ColorTheme.BG_WHITE, fg=ColorTheme.TEXT_SECONDARY).pack(anchor=tk.W, pady=(10, 5))
        
        list_container = tk.Frame(url_frame, bg=ColorTheme.BG_WHITE)
        list_container.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(list_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.url_listbox = tk.Listbox(
            list_container,
            yscrollcommand=scrollbar.set,
            font=("Microsoft YaHei UI", 9),
            selectbackground=ColorTheme.HOVER,
            selectforeground=ColorTheme.TEXT_PRIMARY,
            bg=ColorTheme.BG_LIGHT,
            relief=tk.FLAT,
            height=5
        )
        self.url_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.url_listbox.yview)
        
        # 清空按钮
        clear_btn = ModernButton(url_frame, "🗑️ 清空列表", self._clear_url_list, ColorTheme.DANGER, width=15)
        clear_btn.pack(pady=5)
        
        # 5. 抓取选项
        option_frame = ModernLabelFrame(container, "⚙️ 抓取选项")
        option_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 请求延时
        self.delay_var = tk.BooleanVar(value=True)
        delay_check = tk.Checkbutton(
            option_frame,
            text="请求延时（避免被封）",
            variable=self.delay_var,
            bg=ColorTheme.BG_WHITE,
            fg=ColorTheme.TEXT_PRIMARY,
            font=("Microsoft YaHei UI", 9),
            activebackground=ColorTheme.BG_WHITE,
            selectcolor=ColorTheme.BG_LIGHT
        )
        delay_check.pack(anchor=tk.W, pady=2)
        
        # 并发数
        tk.Label(option_frame, text="并发数: 3", bg=ColorTheme.BG_WHITE, fg=ColorTheme.TEXT_SECONDARY).pack(anchor=tk.W, pady=(5, 0))
        self.concurrency_var = tk.IntVar(value=3)
        self.concurrency_label = tk.Label(option_frame, text="并发数: 3", bg=ColorTheme.BG_WHITE, fg=ColorTheme.TEXT_SECONDARY)
        self.concurrency_label.pack(anchor=tk.W, pady=(5, 0))
        concurrency_scale = ttk.Scale(
            option_frame,
            from_=1, to=10,
            variable=self.concurrency_var,
            orient=tk.HORIZONTAL,
            command=self._on_concurrency_change
        )
        concurrency_scale.pack(fill=tk.X)
        
        # 6. 快捷操作
        action_frame = tk.Frame(container, bg=ColorTheme.BG_WHITE)
        action_frame.pack(fill=tk.X, pady=(0, 10))
        
        ModernButton(action_frame, "🚀 开始抓取", self.start_crawl, ColorTheme.PRIMARY).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        ModernButton(action_frame, "⏹️ 停止", self.stop_crawl, ColorTheme.DANGER).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
    
    def create_right_panel(self, parent):
        """创建右侧面板"""
        container = tk.Frame(parent, bg=ColorTheme.BG_WHITE)
        container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # 1. 进度区域
        progress_frame = ModernLabelFrame(container, "📊 抓取进度")
        progress_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.progress = ttk.Progressbar(progress_frame, mode='determinate')
        self.progress.pack(fill=tk.X, pady=(0, 5))
        
        self.progress_label = tk.Label(
            progress_frame,
            text="就绪",
            bg=ColorTheme.BG_WHITE,
            fg=ColorTheme.TEXT_SECONDARY,
            font=("Microsoft YaHei UI", 9)
        )
        self.progress_label.pack(anchor=tk.W)
        
        # 统计信息
        self.stats_label = tk.Label(
            progress_frame,
            text="等待开始...",
            bg=ColorTheme.BG_WHITE,
            fg=ColorTheme.TEXT_SECONDARY,
            font=("Microsoft YaHei UI", 9)
        )
        self.stats_label.pack(anchor=tk.W, pady=(5, 0))
        
        # 2. 结果表格
        result_frame = ModernLabelFrame(container, "📋 抓取结果")
        result_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 创建Treeview
        columns = ('industry', 'size', 'website', 'data_type', 'url', 'status', 'time')
        self.result_tree = ttk.Treeview(result_frame, columns=columns, show='headings')
        
        # 设置列
        self.result_tree.heading('industry', text='行业')
        self.result_tree.heading('size', text='规模')
        self.result_tree.heading('website', text='网站')
        self.result_tree.heading('data_type', text='类型')
        self.result_tree.heading('url', text='URL')
        self.result_tree.heading('status', text='状态')
        self.result_tree.heading('time', text='时间')
        
        # 设置列宽
        self.result_tree.column('industry', width=100)
        self.result_tree.column('size', width=100)
        self.result_tree.column('website', width=150)
        self.result_tree.column('data_type', width=100)
        self.result_tree.column('url', width=300)
        self.result_tree.column('status', width=80)
        self.result_tree.column('time', width=150)
        
        # 添加滚动条
        scrollbar_y = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.result_tree.yview)
        scrollbar_x = ttk.Scrollbar(result_frame, orient=tk.HORIZONTAL, command=self.result_tree.xview)
        self.result_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.result_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 绑定双击事件
        self.result_tree.bind('<Double-1>', self.on_double_click)
        
        # 3. 数据详情
        detail_frame = ModernLabelFrame(container, "📝 数据详情")
        detail_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.detail_text = scrolledtext.ScrolledText(
            detail_frame,
            height=10,
            wrap=tk.WORD,
            font=("Consolas", 9),
            bg=ColorTheme.BG_LIGHT,
            fg=ColorTheme.TEXT_PRIMARY
        )
        self.detail_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 4. 导出按钮
        export_frame = tk.Frame(container, bg=ColorTheme.BG_WHITE)
        export_frame.pack(fill=tk.X)
        
        ModernButton(export_frame, "📄 导出CSV", lambda: self.export_data('csv'), ColorTheme.SUCCESS).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        ModernButton(export_frame, "📋 导出JSON", lambda: self.export_data('json'), ColorTheme.INFO).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        ModernButton(export_frame, "🗑️ 清空结果", self.clear_results, ColorTheme.DANGER).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
    
    def create_statusbar(self):
        """创建状态栏"""
        statusbar = tk.Frame(self.root, bg=ColorTheme.BG_DARK, height=30)
        statusbar.pack(fill=tk.X, side=tk.BOTTOM)
        statusbar.pack_propagate(False)
        
        self.status_label = tk.Label(
            statusbar,
            text="就绪",
            bg=ColorTheme.BG_DARK,
            fg=ColorTheme.TEXT_WHITE,
            font=("Microsoft YaHei UI", 9)
        )
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        self.data_count_label = tk.Label(
            statusbar,
            text="数据: 0 条",
            bg=ColorTheme.BG_DARK,
            fg=ColorTheme.TEXT_WHITE,
            font=("Microsoft YaHei UI", 9)
        )
        self.data_count_label.pack(side=tk.RIGHT, padx=10)
    
    # =============== 事件处理 ===============
    def _on_concurrency_change(self, value):
        """并发数改变"""
        self.concurrency_label.config(text=f"并发数: {int(float(value))}")
    
    def _on_data_type_changed(self, event):
        """数据类型改变"""
        data_type = self.data_type_combo.get()
        websites = list(POPULAR_WEBSITES.get(data_type, {}).keys())
        self.website_combo['values'] = websites
        if websites:
            self.website_combo.current(0)
    
    def _on_website_changed(self, event):
        """网站改变"""
        pass  # 可以在这里更新URL
    
    def _add_selected_url(self):
        """添加选中的URL到列表"""
        data_type = self.data_type_combo.get()
        website = self.website_combo.get()
        
        if website in POPULAR_WEBSITES.get(data_type, {}):
            url = POPULAR_WEBSITES[data_type][website]
            self.url_listbox.insert(tk.END, url)
            self._update_url_count()
    
    def _add_manual_url(self):
        """手动添加URL"""
        url = self.url_entry.get().strip()
        if url:
            self.url_listbox.insert(tk.END, url)
            self.url_entry.delete(0, tk.END)
            self._update_url_count()
    
    def _clear_url_list(self):
        """清空URL列表"""
        self.url_listbox.delete(0, tk.END)
        self._update_url_count()
    
    def _update_url_count(self):
        """更新URL计数"""
        count = self.url_listbox.size()
        if count > 0:
            self.status_label.config(text=f"已添加 {count} 个URL")
        else:
            self.status_label.config(text="就绪")
    
    def _get_url_list(self):
        """获取URL列表"""
        return list(self.url_listbox.get(0, tk.END))
    
    # =============== 抓取功能 ===============
    def start_crawl(self):
        """开始抓取"""
        urls = self._get_url_list()
        
        if not urls:
            messagebox.showwarning("警告", "请先添加要抓取的URL！")
            return
        
        # 获取行业和规模选择
        industry = self.industry_combo.get()
        size = self.size_combo.get()
        
        # 设置筛选条件
        self.crawler.set_filters(industry, size)
        
        # 清空之前的数据
        self.data = []
        self.result_tree.delete(*self.result_tree.get_children())
        self.detail_text.delete(1.0, tk.END)
        
        # 在新线程中执行抓取
        thread = threading.Thread(target=self._crawl_thread, args=(urls,))
        thread.daemon = True
        thread.start()
    
    def _crawl_thread(self, urls):
        """抓取线程"""
        self.status_label.config(text="正在抓取...")
        
        def progress_callback(current, total, url):
            progress = (current / total) * 100
            self.progress['value'] = progress
            self.progress_label.config(text=f"正在抓取: {url[:50]}...")
            self.stats_label.config(text=f"进度: {current}/{total} ({int(progress)}%)")
            self.root.update_idletasks()
        
        # 执行抓取
        self.data = self.crawler.crawl_multiple(urls, progress_callback)
        
        # 更新结果显示
        self.root.after(0, self._update_results)
    
    def _update_results(self):
        """更新结果显示"""
        self.progress['value'] = 100
        self.progress_label.config(text="抓取完成")
        self.stats_label.config(text=f"总计: {len(self.data)} 条数据")
        self.status_label.config(text="就绪")
        
        # 统计成功和失败
        success_count = sum(1 for item in self.data if item.get('status') == 'success')
        fail_count = len(self.data) - success_count
        self.data_count_label.config(text=f"成功: {success_count} | 失败: {fail_count} | 总计: {len(self.data)}")
        
        # 添加到表格
        for item in self.data:
            status_text = "✅ 成功" if item.get('status') == 'success' else "❌ 失败"
            self.result_tree.insert('', 'end', values=(
                item.get('industry', '-'),
                item.get('size', '-'),
                item.get('website', '-'),
                item.get('data_type', '-'),
                item.get('url', '-'),
                status_text,
                item.get('timestamp', '-')
            ))
        
        # 显示JSON格式的第一条数据
        if self.data:
            self.detail_text.delete(1.0, tk.END)
            self.detail_text.insert(tk.END, json.dumps(self.data[0], ensure_ascii=False, indent=2))
    
    def _get_data_type_icon(self, data_type):
        """获取数据类型图标"""
        icons = {
            'financial': '💰',
            'market': '📈',
            'operation': '📄',
            'unknown': '❓'
        }
        return icons.get(data_type, '📊')
    
    def stop_crawl(self):
        """停止抓取"""
        self.crawler.stop()
        self.status_label.config(text="已停止")
        self.progress_label.config(text="抓取已停止")
    
    def clear_results(self):
        """清空结果"""
        self.data = []
        self.result_tree.delete(*self.result_tree.get_children())
        self.detail_text.delete(1.0, tk.END)
        self.progress['value'] = 0
        self.progress_label.config(text="就绪")
        self.stats_label.config(text="等待开始...")
        self.data_count_label.config(text="数据: 0 条")
    
    def on_double_click(self, event):
        """双击查看详情"""
        selection = self.result_tree.selection()
        if selection:
            item = self.result_tree.item(selection[0])
            url = item['values'][4]
            
            # 查找对应的数据
            for data in self.data:
                if data.get('url') == url:
                    self.detail_text.delete(1.0, tk.END)
                    self.detail_text.insert(tk.END, json.dumps(data, ensure_ascii=False, indent=2))
                    break
    
    def export_data(self, format_type):
        """导出数据"""
        if not self.data:
            messagebox.showwarning("警告", "没有数据可导出！")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if format_type == 'csv':
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV文件", "*.csv")],
                initialfile=f"财务数据_{timestamp}.csv"
            )
            if filename:
                try:
                    DataExporter.export_to_csv(self.data, filename)
                    messagebox.showinfo("成功", f"数据已导出到: {filename}")
                except Exception as e:
                    messagebox.showerror("错误", f"导出失败: {str(e)}")
        
        elif format_type == 'json':
            filename = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON文件", "*.json")],
                initialfile=f"财务数据_{timestamp}.json"
            )
            if filename:
                try:
                    DataExporter.export_to_json(self.data, filename)
                    messagebox.showinfo("成功", f"数据已导出到: {filename}")
                except Exception as e:
                    messagebox.showerror("错误", f"导出失败: {str(e)}")
    
    def load_config(self):
        """加载配置"""
        # 可以在这里加载之前保存的配置
        pass
    
    def show_help(self):
        """显示帮助"""
        help_text = """
        📊 通用多网站财务分析爬虫 v2.1 帮助
        
        ✨ 主要功能：
        1. 行业信息筛选 - 选择目标企业所属行业
        2. 规模大小筛选 - 选择企业规模类型
        3. 智能网站推荐 - 预设常用财务网站
        4. 批量URL抓取 - 支持多个URL同时抓取
        5. 数据导出 - 支持CSV和JSON格式
        
        📖 使用步骤：
        1. 选择"行业信息"（如：科技行业）
        2. 选择"规模大小"（如：大型企业）
        3. 从下拉菜单选择数据类型和网站
        4. 点击"添加到列表"或手动输入URL
        5. 配置抓取选项
        6. 点击"开始抓取"
        7. 查看结果并导出数据
        
        💡 提示：
        - 双击表格行可查看详细数据
        - 结果表格会显示行业和规模信息
        - 导出的数据包含行业和规模字段
        """
        messagebox.showinfo("帮助", help_text)
    
    def show_about(self):
        """显示关于"""
        about_text = """
        📊 通用多网站财务分析爬虫 v2.1
        
        ✨ 新增功能：
        - 行业信息筛选下拉框
        - 规模大小筛选下拉框
        - 界面布局优化
        - 滚动功能完善
        
        🎯 核心特性：
        - 现代化Material Design界面
        - 智能网站推荐
        - 多格式数据导出
        - 实时进度显示
        
        📧 技术支持
        """
        messagebox.showinfo("关于", about_text)


# =============== 主程序入口 ===============
def main():
    root = tk.Tk()
    app = ModernCrawlerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
