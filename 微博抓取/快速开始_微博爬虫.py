"""
微博爬虫快速开始
最简单的运行方式
"""

from weibo_crawler微博爬虫程序 import WeiboCrawler
from weibo_crawler_config微博爬虫配置 import CrawlerConfig


def main():
    """主函数"""
    print("="*70)
    print("微博爬虫快速开始".center(70))
    print("="*70)
    
    # 1. 创建爬虫实例
    crawler = WeiboCrawler()
    
    # 2. 使用配置文件中的设置
    config = CrawlerConfig()
    
    # 3. 设置Cookie（必需！）
    print("\n请设置您的Cookie...")
    cookie = config.COOKIE
    
    if cookie == "XSRF-TOKEN=SmqLbVTJUYhKF7lJWf_OtgHa; SCF=ApITaTxAaHYxxai3EQC1FaeSVg_7q_e2SC8kjbpiey3D7QkJ0-7cVQXGPqiblaldOw5q6CH_8mZXImBVm1nm6WA.; SUB=_2A25EsrRVDeRhGeVO71oS8S3Pzj-IHXVnzkmdrDV8PUNbmtAbLXKskW9NTZZIDnYEE0BhqWja6N3CzdZLfaZsJk_f; SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9W5leiQXHCi9sP_SBexApDse5NHD95Q0ehBRe020e0-0Ws4DqcjUCXXLxKnL12zL12qLxK-LBKBLBKMLxK-LB.eLB.2t; ALF=02_1776177413; WBPSESS=kvAGaynaGZ1zkzCZ4GQGruixx19dCA7hWHSt44cfhwn4Mq3GZ9ggUy_SEti8OCI4qKpSw0uugCgo9Ptb281QcKSWsJyQRIXOvJiAOEfCCUK_x_7EGjpP7j2OkP3T--Yb5VrrWenxojDCFMxxShMxOw==":
        print("[ERROR] Cookie未设置！")
        print("\n请按以下步骤获取Cookie：")
        print("1. 在浏览器中登录微博")
        print("2. 按F12打开开发者工具")
        print("3. 点击 'Network' 标签")
        print("4. 刷新页面，点击任意请求")
        print("5. 在 'Request Headers' 中找到 'Cookie'")
        print("6. 复制完整的Cookie值到 weibo_crawler_config微博爬虫配置.py 的 COOKIE 字段")
        return
    
    crawler.set_cookie(cookie)
    
    # 4. 配置参数
    crawler.set_config(
        delay_range=(config.REQUEST_DELAY_MIN, config.REQUEST_DELAY_MAX),
        retry_times=config.RETRY_TIMES,
        max_weibo=config.MAX_WEIBO
    )
    
    # 5. 获取目标用户ID
    target_uids = config.TARGET_UIDS
    
    if not target_uids:
        print("[ERROR] 未设置目标用户ID！")
        print("请在 weibo_crawler_config微博爬虫配置.py 的 TARGET_UIDS 中添加用户ID")
        return
    
    print(f"\n目标用户ID: {target_uids}")
    print(f"最大抓取数量: {config.MAX_WEIBO} 条/用户")
    print(f"最大页数: {config.MAX_PAGES} 页")
    print(f"请求延时: {config.REQUEST_DELAY_MIN}-{config.REQUEST_DELAY_MAX} 秒")
    
    # 6. 开始抓取
    print("\n" + "="*70)
    print("开始抓取...".center(70))
    print("="*70)
    
    for uid in target_uids:
        print(f"\n[用户ID: {uid}]")
        print("-"*70)
        
        # 清空之前的数据
        crawler.clear_data()
        
        # 抓取该用户的微博
        crawler.crawl_all(uid, max_pages=config.MAX_PAGES)
        
        # 显示统计
        crawler.print_statistics()
        
        # 保存数据
        if crawler.weibo_data:
            from datetime import datetime
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            csv_filename = f"weibo_user_{uid}_{timestamp}.csv"
            json_filename = f"weibo_user_{uid}_{timestamp}.json"
            
            crawler.save_to_csv(csv_filename)
            crawler.save_to_json(json_filename)
            
            print(f"\n数据已保存:")
            print(f"  - CSV: {csv_filename}")
            print(f"  - JSON: {json_filename}")
        else:
            print("\n未抓取到数据")
    
    print("\n" + "="*70)
    print("抓取完成！".center(70))
    print("="*70)


if __name__ == "__main__":
    main()
