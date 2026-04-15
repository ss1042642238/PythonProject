"""
微博爬虫使用示例
演示如何使用微博爬虫进行实际数据抓取
"""

import os
import time
import random
from datetime import datetime
from weibo_crawler微博爬虫程序 import WeiboCrawler, WeiboCrawlerAdvanced, get_cookie_guide


def example_1_single_user():
    """示例1：抓取单个用户的微博"""
    print("\n" + "="*70)
    print("示例1: 抓取单个用户的微博")
    print("="*70)

    # 创建爬虫实例
    crawler = WeiboCrawler()

    # 配置参数
    crawler.set_config(
        delay_range=(3, 6),  # 3-6秒随机延时
        retry_times=3,       # 失败重试3次
        max_weibo=30         # 最多抓取30条
    )

    # 设置Cookie（必需！）
    print("XSRF-TOKEN=SmqLbVTJUYhKF7lJWf_OtgHa; SCF=ApITaTxAaHYxxai3EQC1FaeSVg_7q_e2SC8kjbpiey3D7QkJ0-7cVQXGPqiblaldOw5q6CH_8mZXImBVm1nm6WA.; SUB=_2A25EsrRVDeRhGeVO71oS8S3Pzj-IHXVnzkmdrDV8PUNbmtAbLXKskW9NTZZIDnYEE0BhqWja6N3CzdZLfaZsJk_f; SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9W5leiQXHCi9sP_SBexApDse5NHD95Q0ehBRe020e0-0Ws4DqcjUCXXLxKnL12zL12qLxK-LBKBLBKMLxK-LB.eLB.2t; ALF=02_1776177413; WBPSESS=kvAGaynaGZ1zkzCZ4GQGruixx19dCA7hWHSt44cfhwn4Mq3GZ9ggUy_SEti8OCI4qKpSw0uugCgo9Ptb281QcKSWsJyQRIXOvJiAOEfCCUK_x_7EGjpP7j2OkP3T--Yb5VrrWenxojDCFMxxShMxOw==")
    cookie = input("XSRF-TOKEN=SmqLbVTJUYhKF7lJWf_OtgHa; SCF=ApITaTxAaHYxxai3EQC1FaeSVg_7q_e2SC8kjbpiey3D7QkJ0-7cVQXGPqiblaldOw5q6CH_8mZXImBVm1nm6WA.; SUB=_2A25EsrRVDeRhGeVO71oS8S3Pzj-IHXVnzkmdrDV8PUNbmtAbLXKskW9NTZZIDnYEE0BhqWja6N3CzdZLfaZsJk_f; SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9W5leiQXHCi9sP_SBexApDse5NHD95Q0ehBRe020e0-0Ws4DqcjUCXXLxKnL12zL12qLxK-LBKBLBKMLxK-LB.eLB.2t; ALF=02_1776177413; WBPSESS=kvAGaynaGZ1zkzCZ4GQGruixx19dCA7hWHSt44cfhwn4Mq3GZ9ggUy_SEti8OCI4qKpSw0uugCgo9Ptb281QcKSWsJyQRIXOvJiAOEfCCUK_x_7EGjpP7j2OkP3T--Yb5VrrWenxojDCFMxxShMxOw==").strip()

    if not cookie:
        print("未设置Cookie，将使用演示模式（不会实际抓取）")
        return

    crawler.set_cookie(cookie)

    # 输入用户ID
    uid = input("请输入要抓取的用户ID:1234552257").strip()

    if not uid:
        print("用户ID不能为空")
        return

    # 开始抓取
    print(f"\n开始抓取用户 {1866882821} 的微博...")
    crawler.crawl_all(uid, max_pages=3)

    # 显示统计
    crawler.print_statistics()

    # 保存数据
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    crawler.save_to_csv(f"user_{uid}_{timestamp}.csv")
    crawler.save_to_json(f"user_{uid}_{timestamp}.json")

    print("\n抓取完成！")


def example_2_multiple_users():
    """示例2：批量抓取多个用户的微博"""
    print("\n" + "="*70)
    print("示例2: 批量抓取多个用户的微博")
    print("="*70)

    # 创建爬虫实例
    crawler = WeiboCrawler()

    # 配置参数
    crawler.set_config(
        delay_range=(2, 5),
        retry_times=3,
        max_weibo=50
    )

    # 设置Cookie
    cookie = input("请输入您的Cookie（或按Enter跳过）: ").strip()
    if not cookie:
        print("未设置Cookie，跳过此示例")
        return

    crawler.set_cookie(cookie)

    # 输入用户ID列表
    print("\n请输入要抓取的用户ID列表（每行一个，空行结束）:")
    user_ids = []
    while True:
        uid = input("> ").strip()
        if not uid:
            break
        user_ids.append(uid)

    if not user_ids:
        print("未输入用户ID")
        return

    # 批量抓取
    print(f"\n开始批量抓取 {len(user_ids)} 个用户的微博...")

    all_data = []
    for i, uid in enumerate(user_ids, 1):
        print(f"\n[{i}/{len(user_ids)}] 抓取用户: {uid}")

        # 清空之前的数据
        crawler.clear_data()

        # 抓取该用户的微博
        crawler.crawl_all(uid, max_pages=3)

        # 保存当前用户的数据
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        crawler.save_to_csv(f"user_{uid}_{timestamp}.csv")

        # 添加到总数据中
        all_data.extend(crawler.weibo_data)

        # 用户间延时
        if i < len(user_ids):
            delay = random.randint(5, 10)
            print(f"等待 {delay} 秒后继续...")
            time.sleep(delay)

    # 合并所有数据
    crawler.weibo_data = all_data
    print(f"\n总计抓取 {len(all_data)} 条微博")

    # 保存合并后的数据
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    crawler.save_to_csv(f"all_users_{timestamp}.csv")
    crawler.save_to_json(f"all_users_{timestamp}.json")

    # 显示总统计
    crawler.print_statistics()

    print("\n批量抓取完成！")


def example_3_with_filter():
    """示例3：带过滤条件的抓取"""
    print("\n" + "="*70)
    print("示例3: 带过滤条件的抓取")
    print("="*70)

    crawler = WeiboCrawler()

    # 设置Cookie
    cookie = input("请输入您的Cookie（或按Enter跳过）: ").strip()
    if not cookie:
        print("未设置Cookie，跳过此示例")
        return

    crawler.set_cookie(cookie)

    # 输入用户ID
    uid = input("请输入用户ID: ").strip()
    if not uid:
        return

    # 抓取数据
    print(f"\n抓取用户 {uid} 的微博...")
    crawler.crawl_all(uid, max_pages=5)

    # 过滤数据
    print("\n应用过滤条件...")

    # 过滤1：只保留原创微博
    original_weibos = [w for w in crawler.weibo_data if not w.get('is_retweet')]
    print(f"原创微博: {len(original_weibos)} 条")

    # 过滤2：点赞数大于指定值
    min_attitudes = int(input("输入最小点赞数（默认10）: ") or "10")
    popular_weibos = [w for w in crawler.weibo_data if w.get('attitudes_count', 0) >= min_attitudes]
    print(f"点赞数 >= {min_attitudes}: {len(popular_weibos)} 条")

    # 过滤3：包含特定关键词
    keyword = input("输入关键词（可选）: ").strip()
    if keyword:
        keyword_weibos = [w for w in crawler.weibo_data if keyword in w.get('text', '')]
        print(f"包含关键词 '{keyword}': {len(keyword_weibos)} 条")

    # 保存过滤后的数据
    if original_weibos:
        crawler.weibo_data = original_weibos
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        crawler.save_to_csv(f"filtered_original_{timestamp}.csv")
        print(f"\n已保存过滤后的数据")

    print("\n过滤完成！")


def example_4_data_analysis():
    """示例4：数据分析"""
    print("\n" + "="*70)
    print("示例4: 数据分析")
    print("="*70)

    # 从文件加载数据
    csv_file = input("请输入CSV文件路径（或按Enter使用演示数据）: ").strip()

    if csv_file and os.path.exists(csv_file):
        # 从CSV文件加载
        import csv
        weibo_data = []
        with open(csv_file, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                weibo_data.append(row)

        crawler = WeiboCrawler()
        crawler.weibo_data = weibo_data

    else:
        print("使用演示数据进行分析...")

        # 创建演示数据
        crawler = WeiboCrawler()
        crawler.weibo_data = [
            {
                'weibo_id': '1',
                'text': '今天天气真好 #心情',
                'created_at': '2024-01-01',
                'screen_name': '用户A',
                'attitudes_count': 100,
                'comments_count': 50,
                'reposts_count': 20,
                'is_retweet': False
            },
            {
                'weibo_id': '2',
                'text': '转发了一条微博',
                'created_at': '2024-01-02',
                'screen_name': '用户A',
                'attitudes_count': 30,
                'comments_count': 10,
                'reposts_count': 5,
                'is_retweet': True
            },
            {
                'weibo_id': '3',
                'text': '学习Python编程 @编程学习',
                'created_at': '2024-01-03',
                'screen_name': '用户A',
                'attitudes_count': 200,
                'comments_count': 80,
                'reposts_count': 40,
                'is_retweet': False
            }
        ]

    # 显示统计
    crawler.print_statistics()

    # 额外分析
    print("\n详细分析:")
    print("-" * 60)

    # 1. 点赞TOP5
    sorted_by_attitudes = sorted(crawler.weibo_data,
                                key=lambda x: x.get('attitudes_count', 0),
                                reverse=True)[:5]
    print("\n点赞数TOP5:")
    for i, weibo in enumerate(sorted_by_attitudes, 1):
        print(f"  {i}. {weibo.get('text', '')[:30]}... "
              f"(点赞: {weibo.get('attitudes_count', 0)})")

    # 2. 原创 vs 转发
    original_count = sum(1 for w in crawler.weibo_data if not w.get('is_retweet'))
    retweet_count = sum(1 for w in crawler.weibo_data if w.get('is_retweet'))
    print(f"\n原创微博: {original_count} 条")
    print(f"转发微博: {retweet_count} 条")
    print(f"原创率: {original_count/len(crawler.weibo_data)*100:.1f}%")

    # 3. 时间分布
    dates = {}
    for weibo in crawler.weibo_data:
        date = weibo.get('created_at', '')[:10]  # 只取日期部分
        if date:
            dates[date] = dates.get(date, 0) + 1

    if dates:
        print("\n发布时间分布:")
        for date, count in sorted(dates.items()):
            print(f"  {date}: {count} 条")

    print("\n分析完成！")


def example_5_advanced_crawler():
    """示例5：使用高级爬虫"""
    print("\n" + "="*70)
    print("示例5: 使用高级爬虫（支持代理）")
    print("="*70)

    # 创建高级爬虫
    crawler = WeiboCrawlerAdvanced()

    # 配置代理（可选）
    use_proxy = input("是否使用代理？(y/n, 默认n): ").strip().lower()
    if use_proxy == 'y':
        proxy_url = input("请输入代理地址（如 http://127.0.0.1:7890）: ").strip()
        if proxy_url:
            crawler.set_proxy(proxy_url)

    # 配置参数
    crawler.set_config(
        delay_range=(3, 8),  # 更长的延时
        retry_times=5,        # 更多重试
        max_weibo=100         # 更多数据
    )

    # 设置Cookie
    cookie = input("请输入您的Cookie（或按Enter跳过）: ").strip()
    if not cookie:
        print("未设置Cookie，跳过此示例")
        return

    crawler.set_cookie(cookie)

    # 抓取
    uid = input("请输入用户ID: ").strip()
    if uid:
        crawler.crawl_all(uid, max_pages=5)
        crawler.print_statistics()
        crawler.save_to_csv()

    print("\n高级爬虫演示完成！")


def main_menu():
    """主菜单"""
    print("\n" + "="*70)
    print("微博爬虫使用示例".center(70))
    print("="*70)
    print("\n请选择示例:")
    print("  1. 抓取单个用户的微博")
    print("  2. 批量抓取多个用户的微博")
    print("  3. 带过滤条件的抓取")
    print("  4. 数据分析")
    print("  5. 使用高级爬虫（支持代理）")
    print("  0. 退出")
    print("="*70)


def main():
    """主函数"""
    print("\n" + "="*70)
    print("微博爬虫使用示例程序 v1.0".center(70))
    print("="*70)

    while True:
        main_menu()

        choice = input("\n请输入选项 (0-5): ").strip()

        if choice == '1':
            example_1_single_user()
        elif choice == '2':
            example_2_multiple_users()
        elif choice == '3':
            example_3_with_filter()
        elif choice == '4':
            example_4_data_analysis()
        elif choice == '5':
            example_5_advanced_crawler()
        elif choice == '0':
            print("\n感谢使用，再见！")
            break
        else:
            print("无效选项，请重新选择")

        # 暂停
        if choice != '0':
            input("\n按Enter继续...")


if __name__ == "__main__":
    main()
