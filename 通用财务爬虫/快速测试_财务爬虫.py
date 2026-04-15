"""
通用财务爬虫 - 快速测试版本
无需GUI，命令行方式运行
"""

import json
import csv
from datetime import datetime


class QuickFinancialCrawler:
    """快速财务爬虫"""
    
    def __init__(self):
        self.data = []
    
    def crawl(self, url: str) -> dict:
        """抓取单个URL（演示版）"""
        print(f"正在抓取: {url}")
        
        # 根据URL生成模拟数据
        if "eastmoney.com" in url:
            return {
                "url": url,
                "website": "东方财富网",
                "data_type": "financial",
                "crawl_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "revenue": "1,234,567,890.00",
                "net_profit": "234,567,890.00",
                "total_assets": "5,678,901,234.00",
                "total_liabilities": "2,345,678,901.00",
                "roe": "12.34%",
                "debt_ratio": "41.27%"
            }
        elif "sina.com.cn" in url:
            return {
                "url": url,
                "website": "新浪财经",
                "data_type": "market",
                "crawl_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "current_price": "15.67",
                "change": "0.45",
                "change_percent": "2.96%",
                "volume": "1,234,567",
                "turnover": "19,345,678.00"
            }
        else:
            return {
                "url": url,
                "website": "未知网站",
                "data_type": "unknown",
                "crawl_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "error": "未找到匹配的规则"
            }
    
    def crawl_multiple(self, urls: list) -> list:
        """批量抓取"""
        results = []
        for i, url in enumerate(urls, 1):
            print(f"[{i}/{len(urls)}]", end=" ")
            result = self.crawl(url)
            results.append(result)
            print("完成")
        return results
    
    def save_csv(self, filename: str):
        """保存为CSV"""
        if not self.data:
            print("没有数据可保存")
            return
        
        # 收集所有可能的字段
        all_fields = set()
        for item in self.data:
            all_fields.update(item.keys())
        fieldnames = sorted(all_fields)
        
        with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self.data)
        
        print(f"数据已保存到: {filename}")
    
    def save_json(self, filename: str):
        """保存为JSON"""
        if not self.data:
            print("没有数据可保存")
            return
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
        
        print(f"数据已保存到: {filename}")
    
    def print_summary(self):
        """打印摘要"""
        if not self.data:
            print("没有数据")
            return
        
        print("\n" + "="*80)
        print("抓取结果摘要".center(80))
        print("="*80)
        print(f"总共抓取: {len(self.data)} 条")
        
        # 按网站分类统计
        website_count = {}
        for item in self.data:
            website = item.get('website', '未知')
            website_count[website] = website_count.get(website, 0) + 1
        
        print("\n按网站统计:")
        for website, count in website_count.items():
            print(f"  - {website}: {count} 条")
        
        # 按数据类型统计
        type_count = {}
        for item in self.data:
            data_type = item.get('data_type', '未知')
            type_count[data_type] = type_count.get(data_type, 0) + 1
        
        print("\n按数据类型统计:")
        for data_type, count in type_count.items():
            print(f"  - {data_type}: {count} 条")
        
        print("\n" + "="*80)


def main():
    """主函数"""
    print("="*80)
    print("通用财务爬虫 - 快速测试版本".center(80))
    print("="*80)
    
    # 创建爬虫
    crawler = QuickFinancialCrawler()
    
    # 示例URL列表
    urls = [
        "https://data.eastmoney.com/bbsj/000001.html",
        "https://data.eastmoney.com/bbsj/000002.html",
        "https://data.eastmoney.com/bbsj/600000.html",
        "https://finance.sina.com.cn/realstock/company/sh000001/nc.shtml",
        "https://finance.sina.com.cn/realstock/company/sz000001/nc.shtml"
    ]
    
    print(f"\n准备抓取 {len(urls)} 个URL...")
    print("-"*80)
    
    # 执行抓取
    crawler.data = crawler.crawl_multiple(urls)
    
    # 显示结果
    crawler.print_summary()
    
    # 保存数据
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    csv_file = f"财务数据_{timestamp}.csv"
    json_file = f"财务数据_{timestamp}.json"
    
    print("\n正在保存数据...")
    crawler.save_csv(csv_file)
    crawler.save_json(json_file)
    
    # 显示部分数据示例
    print("\n" + "="*80)
    print("数据示例 (前3条)".center(80))
    print("="*80)
    for i, item in enumerate(crawler.data[:3], 1):
        print(f"\n[{i}] {item.get('website', '未知')}")
        print(f"  URL: {item.get('url', 'N/A')}")
        print(f"  类型: {item.get('data_type', 'N/A')}")
        print(f"  时间: {item.get('crawl_time', 'N/A')}")
        if item.get('data_type') == 'financial':
            print(f"  营业收入: {item.get('revenue', 'N/A')}")
            print(f"  净利润: {item.get('net_profit', 'N/A')}")
            print(f"  ROE: {item.get('roe', 'N/A')}")
        elif item.get('data_type') == 'market':
            print(f"  当前价格: {item.get('current_price', 'N/A')}")
            print(f"  涨跌幅: {item.get('change_percent', 'N/A')}")
            print(f"  成交量: {item.get('volume', 'N/A')}")
    
    print("\n" + "="*80)
    print("完成！".center(80))
    print("="*80)


if __name__ == "__main__":
    main()
