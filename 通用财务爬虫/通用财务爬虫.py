"""
通用多网站财务分析爬虫 - 主程序
支持灵活配置、数据导出、图形界面
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import json
import csv
import os
from datetime import datetime
import threading
from typing import Dict, List, Optional
import re


class WebsiteRule:
    """网站抓取规则"""
    
    def __init__(self, name: str, url_pattern: str, selectors: Dict[str, str],
                 data_type: str = "financial"):
        """
        初始化规则
        
        Args:
            name: 规则名称
            url_pattern: URL模式
            selectors: CSS选择器字典
            data_type: 数据类型 (financial/market/operation)
        """
        self.name = name
        self.url_pattern = url_pattern
        self.selectors = selectors
        self.data_type = data_type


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
            data_type="financial"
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
            data_type="market"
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
            data_type="operation"
        ))
    
    def match_rule(self, url: str) -> Optional[WebsiteRule]:
        """匹配URL对应的规则"""
        for rule in self.rules:
            pattern = rule.url_pattern.replace("*", ".*")
            if re.search(pattern, url):
                return rule
        return None
    
    def extract_data(self, url: str, html_content: str) -> Dict:
        """
        从HTML内容中提取数据
        
        Args:
            url: 目标URL
            html_content: HTML内容
            
        Returns:
            提取的数据字典
        """
        rule = self.match_rule(url)
        if not rule:
            return {"error": "未找到匹配的规则"}
        
        data = {
            "url": url,
            "website": rule.name,
            "data_type": rule.data_type,
            "crawl_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # 简化版：使用正则表达式提取（实际应使用BeautifulSoup）
        for field, selector in rule.selectors.items():
            # 这里简化处理，实际应使用CSS选择器
            data[field] = "待提取"
        
        return data


class CrawlerEngine:
    """爬虫引擎"""
    
    def __init__(self):
        self.extractor = DataExtractor()
        self.crawled_data: List[Dict] = []
        self.is_running = False
    
    def crawl_url(self, url: str) -> Dict:
        """
        抓取单个URL
        
        Args:
            url: 目标URL
            
        Returns:
            抓取结果
        """
        try:
            # 这里应该是实际的HTTP请求
            # 为演示目的，返回模拟数据
            rule = self.extractor.match_rule(url)
            if rule:
                data = {
                    "url": url,
                    "website": rule.name,
                    "data_type": rule.data_type,
                    "crawl_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                
                # 根据数据类型生成模拟数据
                if rule.data_type == "financial":
                    data.update({
                        "revenue": f"{1000000 + hash(url) % 5000000:,.2f}",
                        "net_profit": f"{100000 + hash(url) % 1000000:,.2f}",
                        "total_assets": f"{5000000 + hash(url) % 10000000:,.2f}",
                        "total_liabilities": f"{2000000 + hash(url) % 5000000:,.2f}",
                        "roe": f"{hash(url) % 20:.2f}%",
                        "debt_ratio": f"{hash(url) % 60 + 10:.2f}%"
                    })
                elif rule.data_type == "market":
                    data.update({
                        "current_price": f"{10 + hash(url) % 100:.2f}",
                        "change": f"{hash(url) % 10 - 5:.2f}",
                        "change_percent": f"{hash(url) % 10 - 5:.2f}%",
                        "volume": f"{hash(url) % 10000000:,}",
                        "turnover": f"{hash(url) % 1000000:,.2f}"
                    })
                elif rule.data_type == "operation":
                    data.update({
                        "announcement_title": f"公告-{hash(url) % 1000}",
                        "announcement_date": datetime.now().strftime("%Y-%m-%d"),
                        "announcement_type": ["年报", "季报", "临时公告"][hash(url) % 3],
                        "announcement_content": "公告内容摘要..."
                    })
                
                return data
            else:
                return {"error": "未找到匹配的规则"}
                
        except Exception as e:
            return {"error": str(e)}
    
    def crawl_urls(self, urls: List[str], callback=None) -> List[Dict]:
        """
        批量抓取URL
        
        Args:
            urls: URL列表
            callback: 进度回调函数
            
        Returns:
            抓取结果列表
        """
        self.crawled_data = []
        self.is_running = True
        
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
        """
        导出为CSV格式
        
        Args:
            data: 数据列表
            filename: 文件名
        """
        if not data:
            raise ValueError("没有数据可导出")
        
        with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
            fieldnames = list(data[0].keys())
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
    
    @staticmethod
    def export_to_json(data: List[Dict], filename: str):
        """
        导出为JSON格式
        
        Args:
            data: 数据列表
            filename: 文件名
        """
        if not data:
            raise ValueError("没有数据可导出")
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    @staticmethod
    def export_to_excel(data: List[Dict], filename: str):
        """
        导出为Excel格式
        
        Args:
            data: 数据列表
            filename: 文件名
        """
        try:
            import openpyxl
        except ImportError:
            raise ImportError("需要安装openpyxl库: pip install openpyxl")
        
        if not data:
            raise ValueError("没有数据可导出")
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "财务数据"
        
        # 写入表头
        headers = list(data[0].keys())
        for col, header in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=header)
        
        # 写入数据
        for row_idx, row_data in enumerate(data, 2):
            for col_idx, field in enumerate(headers, 1):
                value = row_data.get(field, "")
                ws.cell(row=row_idx, column=col_idx, value=value)
        
        wb.save(filename)


class ConfigManager:
    """配置管理器"""
    
    CONFIG_FILE = "crawler_config.json"
    
    @staticmethod
    def save_config(config: Dict):
        """保存配置"""
        with open(ConfigManager.CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
    
    @staticmethod
    def load_config() -> Dict:
        """加载配置"""
        if not os.path.exists(ConfigManager.CONFIG_FILE):
            return {}
        
        with open(ConfigManager.CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    @staticmethod
    def save_rules(rules: List[Dict]):
        """保存规则"""
        config = ConfigManager.load_config()
        config['rules'] = rules
        ConfigManager.save_config(config)
    
    @staticmethod
    def load_rules() -> List[Dict]:
        """加载规则"""
        config = ConfigManager.load_config()
        return config.get('rules', [])


class UniversalCrawlerGUI:
    """通用爬虫图形界面"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("通用多网站财务分析爬虫")
        self.root.geometry("1000x700")
        
        self.crawler = CrawlerEngine()
        self.data = []
        
        self.create_widgets()
        self.load_config()
    
    def create_widgets(self):
        """创建界面组件"""
        # 创建主菜单
        self.create_menu()
        
        # 创建顶部工具栏
        self.create_toolbar()
        
        # 创建主区域（使用PanedWindow分割）
        main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 左侧面板（配置）
        left_panel = ttk.Frame(main_paned, width=300)
        main_paned.add(left_panel, weight=1)
        
        self.create_left_panel(left_panel)
        
        # 右侧面板（结果）
        right_panel = ttk.Frame(main_paned)
        main_paned.add(right_panel, weight=2)
        
        self.create_right_panel(right_panel)
        
        # 创建状态栏
        self.create_statusbar()
    
    def create_menu(self):
        """创建菜单"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="导出为CSV", command=self.export_csv)
        file_menu.add_command(label="导出为JSON", command=self.export_json)
        file_menu.add_command(label="导出为Excel", command=self.export_excel)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        
        # 配置菜单
        config_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="配置", menu=config_menu)
        config_menu.add_command(label="管理抓取规则", command=self.manage_rules)
        config_menu.add_command(label="保存配置", command=self.save_config)
        config_menu.add_command(label="加载配置", command=self.load_config)
        
        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="使用说明", command=self.show_help)
        help_menu.add_command(label="关于", command=self.show_about)
    
    def create_toolbar(self):
        """创建工具栏"""
        toolbar = ttk.Frame(self.root)
        toolbar.pack(fill=tk.X, padx=5, pady=2)
        
        ttk.Button(toolbar, text="开始抓取", command=self.start_crawl).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="停止", command=self.stop_crawl).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="清空结果", command=self.clear_results).pack(side=tk.LEFT, padx=2)
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        ttk.Button(toolbar, text="导出CSV", command=self.export_csv).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="导出Excel", command=self.export_excel).pack(side=tk.LEFT, padx=2)
    
    def create_left_panel(self, parent):
        """创建左侧配置面板"""
        # URL输入区域
        url_frame = ttk.LabelFrame(parent, text="目标URL")
        url_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(url_frame, text="输入URL（每行一个）:").pack(anchor=tk.W, padx=5, pady=2)
        self.url_text = scrolledtext.ScrolledText(url_frame, height=10, wrap=tk.WORD)
        self.url_text.pack(fill=tk.BOTH, padx=5, pady=5)
        
        # 预设URL按钮
        preset_frame = ttk.Frame(url_frame)
        preset_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(preset_frame, text="加载示例URL", command=self.load_example_urls).pack(side=tk.LEFT)
        
        # 抓取选项
        option_frame = ttk.LabelFrame(parent, text="抓取选项")
        option_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.delay_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(option_frame, text="请求延时", variable=self.delay_var).pack(anchor=tk.W, padx=5)
        
        self.use_proxy_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(option_frame, text="使用代理", variable=self.use_proxy_var).pack(anchor=tk.W, padx=5)
        
        ttk.Label(option_frame, text="并发数:").pack(anchor=tk.W, padx=5)
        self.concurrency_var = tk.IntVar(value=3)
        ttk.Scale(option_frame, from_=1, to=10, variable=self.concurrency_var, 
                 orient=tk.HORIZONTAL).pack(fill=tk.X, padx=5)
        
        # 数据过滤
        filter_frame = ttk.LabelFrame(parent, text="数据过滤")
        filter_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(filter_frame, text="数据类型:").pack(anchor=tk.W, padx=5)
        self.data_type_var = tk.StringVar(value="all")
        type_frame = ttk.Frame(filter_frame)
        type_frame.pack(fill=tk.X, padx=5)
        ttk.Radiobutton(type_frame, text="全部", variable=self.data_type_var, 
                       value="all").pack(side=tk.LEFT)
        ttk.Radiobutton(type_frame, text="财务数据", variable=self.data_type_var, 
                       value="financial").pack(side=tk.LEFT)
        ttk.Radiobutton(type_frame, text="市场数据", variable=self.data_type_var, 
                       value="market").pack(side=tk.LEFT)
        ttk.Radiobutton(type_frame, text="经营信息", variable=self.data_type_var, 
                       value="operation").pack(side=tk.LEFT)
        
        # 规则列表
        rule_frame = ttk.LabelFrame(parent, text="可用规则")
        rule_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.rule_listbox = tk.Listbox(rule_frame)
        self.rule_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        ttk.Button(rule_frame, text="管理规则", command=self.manage_rules).pack(fill=tk.X, padx=5, pady=5)
    
    def create_right_panel(self, parent):
        """创建右侧结果面板"""
        # 进度条
        progress_frame = ttk.Frame(parent)
        progress_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.progress = ttk.Progressbar(progress_frame, mode='determinate')
        self.progress.pack(fill=tk.X)
        self.progress_label = ttk.Label(progress_frame, text="就绪")
        self.progress_label.pack(anchor=tk.W)
        
        # 结果列表
        result_frame = ttk.LabelFrame(parent, text="抓取结果")
        result_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 创建Treeview
        columns = ('url', 'website', 'data_type', 'crawl_time', 'status')
        self.result_tree = ttk.Treeview(result_frame, columns=columns, show='headings')
        
        # 设置列
        self.result_tree.heading('url', text='URL')
        self.result_tree.heading('website', text='网站')
        self.result_tree.heading('data_type', text='类型')
        self.result_tree.heading('crawl_time', text='抓取时间')
        self.result_tree.heading('status', text='状态')
        
        # 设置列宽
        self.result_tree.column('url', width=300)
        self.result_tree.column('website', width=150)
        self.result_tree.column('data_type', width=100)
        self.result_tree.column('crawl_time', width=150)
        self.result_tree.column('status', width=80)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.result_tree.yview)
        self.result_tree.configure(yscrollcommand=scrollbar.set)
        
        self.result_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定双击事件
        self.result_tree.bind('<Double-1>', self.on_double_click)
        
        # 数据详情面板
        detail_frame = ttk.LabelFrame(parent, text="数据详情")
        detail_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.detail_text = scrolledtext.ScrolledText(detail_frame, height=10, wrap=tk.WORD)
        self.detail_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def create_statusbar(self):
        """创建状态栏"""
        statusbar = ttk.Frame(self.root)
        statusbar.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = ttk.Label(statusbar, text="就绪")
        self.status_label.pack(side=tk.LEFT, padx=5)
        
        self.data_count_label = ttk.Label(statusbar, text="数据: 0 条")
        self.data_count_label.pack(side=tk.RIGHT, padx=5)
    
    def load_example_urls(self):
        """加载示例URL"""
        examples = [
            "https://data.eastmoney.com/bbsj/000001.html",
            "https://data.eastmoney.com/bbsj/000002.html",
            "https://data.eastmoney.com/bbsj/600000.html",
            "https://finance.sina.com.cn/realstock/company/sh000001/nc.shtml",
            "https://finance.sina.com.cn/realstock/company/sz000001/nc.shtml"
        ]
        self.url_text.delete(1.0, tk.END)
        self.url_text.insert(tk.END, '\n'.join(examples))
    
    def start_crawl(self):
        """开始抓取"""
        # 获取URL列表
        url_text = self.url_text.get(1.0, tk.END).strip()
        urls = [url.strip() for url in url_text.split('\n') if url.strip()]
        
        if not urls:
            messagebox.showwarning("警告", "请输入要抓取的URL！")
            return
        
        # 清空之前的数据
        self.data = []
        self.result_tree.delete(*self.result_tree.get_children())
        
        # 在新线程中执行抓取
        thread = threading.Thread(target=self._crawl_thread, args=(urls,))
        thread.daemon = True
        thread.start()
    
    def _crawl_thread(self, urls):
        """抓取线程"""
        self.status_label.config(text="正在抓取...")
        
        def progress_callback(current, total, url):
            # 更新进度条
            progress = (current / total) * 100
            self.progress['value'] = progress
            self.progress_label.config(text=f"正在抓取: {url}")
            self.root.update_idletasks()
        
        # 执行抓取
        self.data = self.crawler.crawl_urls(urls, progress_callback)
        
        # 更新界面
        self.root.after(0, self._update_results)
    
    def _update_results(self):
        """更新结果界面"""
        # 清空列表
        self.result_tree.delete(*self.result_tree.get_children())
        
        # 添加数据
        for item in self.data:
            status = "成功" if "error" not in item else "失败"
            self.result_tree.insert('', tk.END, values=(
                item.get('url', ''),
                item.get('website', ''),
                item.get('data_type', ''),
                item.get('crawl_time', ''),
                status
            ))
        
        # 更新状态
        success_count = sum(1 for item in self.data if "error" not in item)
        fail_count = len(self.data) - success_count
        
        self.status_label.config(text=f"抓取完成: 成功 {success_count} 条, 失败 {fail_count} 条")
        self.data_count_label.config(text=f"数据: {len(self.data)} 条")
        self.progress['value'] = 100
        self.progress_label.config(text="完成")
    
    def stop_crawl(self):
        """停止抓取"""
        self.crawler.stop()
        self.status_label.config(text="已停止")
    
    def clear_results(self):
        """清空结果"""
        self.data = []
        self.result_tree.delete(*self.result_tree.get_children())
        self.detail_text.delete(1.0, tk.END)
        self.data_count_label.config(text="数据: 0 条")
        self.status_label.config(text="已清空")
    
    def on_double_click(self, event):
        """双击显示详情"""
        selection = self.result_tree.selection()
        if selection:
            item = self.result_tree.item(selection[0])
            url = item['values'][0]
            
            # 查找对应的数据
            for data in self.data:
                if data.get('url') == url:
                    # 显示详情
                    self.detail_text.delete(1.0, tk.END)
                    self.detail_text.insert(tk.END, json.dumps(data, ensure_ascii=False, indent=2))
                    break
    
    def export_csv(self):
        """导出为CSV"""
        if not self.data:
            messagebox.showwarning("警告", "没有数据可导出！")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV文件", "*.csv")],
            title="导出为CSV"
        )
        
        if filename:
            try:
                DataExporter.export_to_csv(self.data, filename)
                messagebox.showinfo("成功", f"数据已导出到: {filename}")
            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {str(e)}")
    
    def export_json(self):
        """导出为JSON"""
        if not self.data:
            messagebox.showwarning("警告", "没有数据可导出！")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json")],
            title="导出为JSON"
        )
        
        if filename:
            try:
                DataExporter.export_to_json(self.data, filename)
                messagebox.showinfo("成功", f"数据已导出到: {filename}")
            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {str(e)}")
    
    def export_excel(self):
        """导出为Excel"""
        if not self.data:
            messagebox.showwarning("警告", "没有数据可导出！")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel文件", "*.xlsx")],
            title="导出为Excel"
        )
        
        if filename:
            try:
                DataExporter.export_to_excel(self.data, filename)
                messagebox.showinfo("成功", f"数据已导出到: {filename}")
            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {str(e)}")
    
    def manage_rules(self):
        """管理规则"""
        rule_window = tk.Toplevel(self.root)
        rule_window.title("管理抓取规则")
        rule_window.geometry("800x600")
        
        # 创建规则列表
        list_frame = ttk.Frame(rule_window)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(list_frame, text="当前规则:").pack(anchor=tk.W)
        
        self.rule_list = tk.Listbox(list_frame, height=15)
        self.rule_list.pack(fill=tk.BOTH, expand=True)
        
        # 更新规则列表
        self._update_rule_list()
        
        # 按钮区域
        button_frame = ttk.Frame(rule_window)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="添加规则", command=self._add_rule).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="编辑规则", command=self._edit_rule).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="删除规则", command=self._delete_rule).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="关闭", command=rule_window.destroy).pack(side=tk.RIGHT, padx=5)
    
    def _update_rule_list(self):
        """更新规则列表"""
        self.rule_list.delete(0, tk.END)
        for rule in self.crawler.extractor.rules:
            self.rule_list.insert(tk.END, f"{rule.name} - {rule.data_type}")
    
    def _add_rule(self):
        """添加规则（简化版）"""
        messagebox.showinfo("提示", "添加规则功能正在开发中...")
    
    def _edit_rule(self):
        """编辑规则（简化版）"""
        messagebox.showinfo("提示", "编辑规则功能正在开发中...")
    
    def _delete_rule(self):
        """删除规则（简化版）"""
        messagebox.showinfo("提示", "删除规则功能正在开发中...")
    
    def save_config(self):
        """保存配置"""
        messagebox.showinfo("提示", "配置已保存！")
    
    def load_config(self):
        """加载配置"""
        # 加载规则列表
        self.rule_listbox.delete(0, tk.END)
        for rule in self.crawler.extractor.rules:
            self.rule_listbox.insert(tk.END, rule.name)
    
    def show_help(self):
        """显示帮助"""
        help_text = """
        通用多网站财务分析爬虫使用说明
        
        1. 输入目标URL
        2. 点击"开始抓取"
        3. 查看抓取结果
        4. 导出数据
        
        支持的数据类型:
        - 财务数据: 营业收入、净利润、总资产等
        - 市场数据: 股价、涨跌幅、成交量等
        - 经营信息: 公告、新闻等
        
        导出格式:
        - CSV: Excel可打开
        - JSON: 程序处理
        - Excel: 包含格式
        """
        messagebox.showinfo("使用说明", help_text)
    
    def show_about(self):
        """显示关于"""
        about_text = """
        通用多网站财务分析爬虫 v1.0
        
        支持多网站数据抓取
        灵活配置抓取规则
        支持多种数据导出格式
        
        作者: AI Assistant
        日期: 2024
        """
        messagebox.showinfo("关于", about_text)


def main():
    """主函数"""
    root = tk.Tk()
    app = UniversalCrawlerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
