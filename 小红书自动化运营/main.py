"""
小红书自动化运营系统 - 主程序
职场成长赛道
"""
import random
import sys
import argparse
from pathlib import Path
from utils.logger import log
from config import TRACK_INFO, BASE_DIR
from scheduler import TaskScheduler


def print_banner():
    """打印横幅"""
    banner = """
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║        小红书自动化运营系统 - 职场成长赛道 v1.0                 ║
║                                                                ║
║        功能: 数据采集 | 内容改写 | 自动发布                    ║
║        特点: 非真人出镜 | 图文内容 | 定时运营                  ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_menu():
    """打印菜单"""
    menu = """
【主菜单】

1. 初始化配置
   1.1 初始化数据库
   1.2 添加Cookie
   1.3 添加代理

2. 数据采集
   2.1 抓取爆款内容
   2.2 分析爆款规律
   2.3 导出Excel

3. 内容生成
   3.1 批量改写内容
   3.2 生成完整笔记

4. 自动发布
   4.1 登录账号
   4.2 手动发布笔记
   4.3 批量发布

5. 定时任务
   5.1 启动调度器
   5.2 手动执行任务
   5.3 查看任务状态

0. 退出

"""
    print(menu)


def init_database():
    """初始化数据库"""
    log.info("正在初始化数据库...")

    try:
        from database.init_data import init_database, test_connection

        if test_connection():
            if init_database():
                print("✓ 数据库初始化成功")
            else:
                print("✗ 数据库初始化失败")
        else:
            print("✗ 数据库连接失败")
            print("\n请检查配置文件 config.py 中的 DB_CONFIG")
            print("确保MySQL已启动且配置正确")

    except Exception as e:
        log.error(f"初始化数据库失败: {e}")
        print(f"✗ 错误: {e}")


def add_cookie():
    """添加Cookie"""
    print("\n【添加Cookie】")
    print("请按以下步骤获取Cookie:")
    print("1. 打开浏览器,访问 https://www.xiaohongshu.com/")
    print("2. 登录您的账号")
    print("3. 按F12打开开发者工具")
    print("4. 切换到 Network 标签")
    print("5. 刷新页面,找到任意请求")
    print("6. 在请求头中找到 Cookie,复制全部内容\n")

    cookie = input("请粘贴Cookie (或输入 'q' 取消): ").strip()

    if cookie.lower() == 'q':
        return

    if cookie:
        try:
            from utils.cookie_pool import cookie_pool
            cookie_pool.add_cookie(cookie)
            print("✓ Cookie添加成功")
            log.info(f"添加新Cookie,当前Cookie数量: {cookie_pool.get_status()['total']}")
        except Exception as e:
            print(f"✗ 添加Cookie失败: {e}")
    else:
        print("✗ Cookie不能为空")


def add_proxy():
    """添加代理"""
    print("\n【添加代理】")
    print("代理格式示例: http://127.0.0.1:7890")

    proxy = input("请输入代理地址 (或输入 'q' 取消): ").strip()

    if proxy.lower() == 'q':
        return

    if proxy:
        try:
            from utils.proxy_pool import proxy_pool
            proxy_pool.add_proxy(proxy, 'http')
            print("✓ 代理添加成功")
            log.info(f"添加新代理: {proxy}")
        except Exception as e:
            print(f"✗ 添加代理失败: {e}")
    else:
        print("✗ 代理不能为空")


def crawl_hot_notes():
    """抓取爆款内容"""
    print("\n【抓取爆款内容】")

    print(f"可用关键词: {', '.join(TRACK_IN
    FO['keywords'][:5])}...")
    keyword = input("请输入搜索关键词 (留空使用默认): ").strip()

    if not keyword:
        keyword = random.choice(TRACK_INFO['keywords'])
        print(f"使用默认关键词: {keyword}")

    max_count = input("请输入抓取数量 (默认20): ").strip()
    max_count = int(max_count) if max_count.isdigit() else 20

    try:
        # 优先使用简单爬虫（requests版，支持模拟数据）
        try:
            from xiaohongshu_simple_crawler import XiaohongshuSimpleCrawler
            crawler = XiaohongshuSimpleCrawler()
            hot_notes = crawler.search_notes(keyword, pages=1)
            if not hot_notes:
                hot_notes = []
        except Exception as e:
            log.warning(f"简单爬虫失败，尝试浏览器爬虫: {e}")
            try:
                from xiaohongshu_browser_crawler import XiaohongshuBrowserCrawler
                crawler = XiaohongshuBrowserCrawler()
                hot_notes = crawler.search_notes(keyword, pages=1)
            except:
                hot_notes = []
        
        print(f"\n开始抓取: {keyword}, 数量: {max_count}")

        if hot_notes:
            print(f"\n✓ 成功抓取 {len(hot_notes)} 条爆款内容")

            # 显示前3条
            print("\n【爆款内容预览】")
            for i, note in enumerate(hot_notes[:3], 1):
                # 兼容不同字段名
                like_count = note.get('like_count') or note.get('liked_count') or note.get('interact_info', {}).get('liked_count', 0)
                collect_count = note.get('collect_count') or note.get('collected_count') or note.get('interact_info', {}).get('collected_count', 0)
                quality = note.get('quality_level', 'unknown')
                
                print(f"\n{i}. {note['title'][:50]}...")
                print(f"   点赞: {like_count}, 收藏: {collect_count}")
                print(f"   质量等级: {quality}")

            # 询问是否导出
            export = input("\n是否导出到Excel? (y/n): ").strip().lower()
            if export == 'y':
                filename = f"爆款内容_{keyword}_{max_count}条.xlsx"
                crawler.export_to_excel(hot_notes, filename)
        else:
            print("✗ 未抓取到任何内容")
            print("\n可能原因:")
            print("- 未设置Cookie (选择 1.2 添加)")
            print("- Cookie已失效")
            print("- 请求过于频繁")

    except Exception as e:
        log.error(f"抓取失败: {e}", exc_info=True)
        print(f"✗ 抓取失败: {e}")


def analyze_hot_notes():
    """分析爆款规律"""
    print("\n【分析爆款规律】")

    try:
        from content_analyzer import ContentAnalyzer
        from xiaohongshu_crawler import XiaohongshuCrawler

        # 先抓取数据
        print("正在抓取数据用于分析...")
        crawler = XiaohongshuCrawler()
        hot_notes = crawler.crawl_hot_notes(max_count=30)

        if not hot_notes:
            print("✗ 没有数据可供分析")
            return

        # 分析数据
        print("\n正在分析数据...")
        analyzer = ContentAnalyzer()
        analysis = analyzer.full_analysis(hot_notes)

        # 生成报告
        report = analyzer.generate_analysis_report(analysis)
        print("\n" + report)

    except Exception as e:
        log.error(f"分析失败: {e}", exc_info=True)
        print(f"✗ 分析失败: {e}")


def generate_content():
    """批量改写内容"""
    print("\n【批量改写内容】")

    try:
        from content_rewriter import ContentRewriter
        from xiaohongshu_crawler import XiaohongshuCrawler

        # 抓取爆款内容
        print("正在抓取爆款内容...")
        crawler = XiaohongshuCrawler()
        hot_notes = crawler.crawl_hot_notes(max_count=20)

        if not hot_notes:
            print("✗ 没有爆款内容可供改写")
            return

        # 批量生成
        count = input("请输入生成数量 (默认10): ").strip()
        count = int(count) if count.isdigit() else 10

        print(f"\n正在生成 {count} 条新内容...")
        rewriter = ContentRewriter()
        generated_notes = rewriter.batch_generate(hot_notes, count)

        if generated_notes:
            print(f"\n✓ 成功生成 {len(generated_notes)} 条内容")

            # 显示生成的笔记
            print("\n【生成内容预览】")
            for i, note in enumerate(generated_notes[:3], 1):
                print(f"\n{i}. {note['title']}")
                print(f"   原创度: {note['originality_score']}%")
                print(f"   标签: {', '.join(note['tags'][:3])}")

            # TODO: 保存到数据库
            print("\n提示: 保存到数据库功能待实现")
        else:
            print("✗ 未生成任何内容 (原创度不足)")

    except Exception as e:
        log.error(f"生成内容失败: {e}", exc_info=True)
        print(f"✗ 生成内容失败: {e}")


def manual_publish():
    """手动发布笔记"""
    print("\n【手动发布笔记】")

    try:
        from auto_publisher import AutoPublisher

        publisher = AutoPublisher(headless=False)

        if publisher.login():
            print("✓ 登录成功")

            # TODO: 从数据库获取待发布内容
            print("\n提示: 从数据库获取内容功能待实现")
            print("当前为演示模式")

            # 演示打开发布页面
            publisher.browser.get('https://creator.xiaohongshu.com/publish/publish')
            print("\n已打开发布页面,请手动操作")
            print("按Enter键关闭浏览器...")
            input()
        else:
            print("✗ 登录失败")

        publisher.close()

    except Exception as e:
        log.error(f"手动发布失败: {e}", exc_info=True)
        print(f"✗ 手动发布失败: {e}")


def start_scheduler():
    """启动调度器"""
    print("\n【启动调度器】")
    print("调度器将自动执行以下任务:")
    print("- 数据采集: 每6小时")
    print("- 内容改写: 每天2/8/14/20点")
    print("- 自动发布: 每天7-9/12-14/18-22点")
    print("\n按Ctrl+C停止调度器")

    try:
        confirm = input("\n确认启动? (y/n): ").strip().lower()
        if confirm == 'y':
            scheduler = TaskScheduler()
            scheduler.start()
        else:
            print("已取消")
    except KeyboardInterrupt:
        print("\n调度器已停止")


def run_once():
    """手动执行一次任务"""
    print("\n【手动执行任务】")
    print("1. 数据采集任务")
    print("2. 内容改写任务")
    print("3. 自动发布任务")
    print("4. 全部任务")

    choice = input("\n请选择任务 (1-4): ").strip()

    task_map = {
        '1': 'crawler',
        '2': 'rewriter',
        '3': 'publisher',
        '4': 'all'
    }

    if choice in task_map:
        try:
            scheduler = TaskScheduler()
            scheduler.run_once(task_map[choice])
        except Exception as e:
            log.error(f"任务执行失败: {e}", exc_info=True)
            print(f"✗ 任务执行失败: {e}")
    else:
        print("✗ 无效选择")


def main():
    """主函数"""
    import random

    print_banner()

    while True:
        print_menu()

        choice = input("请选择功能 (0-5): ").strip()

        if choice == '0':
            print("\n感谢使用,再见!")
            break

        elif choice == '1':
            print("\n【初始化配置】")
            print("1.1 初始化数据库")
            print("1.2 添加Cookie")
            print("1.3 添加代理")
            sub_choice = input("请选择 (1.1-1.3): ").strip()

            if sub_choice == '1.1':
                init_database()
            elif sub_choice == '1.2':
                add_cookie()
            elif sub_choice == '1.3':
                add_proxy()

        elif choice == '2':
            print("\n【数据采集】")
            print("2.1 抓取爆款内容")
            print("2.2 分析爆款规律")
            sub_choice = input("请选择 (2.1-2.2): ").strip()

            if sub_choice == '2.1':
                crawl_hot_notes()
            elif sub_choice == '2.2':
                analyze_hot_notes()

        elif choice == '3':
            generate_content()

        elif choice == '4':
            print("\n【自动发布】")
            print("4.1 手动发布笔记")
            sub_choice = input("请选择 (4.1): ").strip()

            if sub_choice == '4.1':
                manual_publish()

        elif choice == '5':
            print("\n【定时任务】")
            print("5.1 启动调度器")
            print("5.2 手动执行任务")
            sub_choice = input("请选择 (5.1-5.2): ").strip()

            if sub_choice == '5.1':
                start_scheduler()
            elif sub_choice == '5.2':
                run_once()

        else:
            print("✗ 无效选择,请重新输入")

        input("\n按Enter键继续...")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n程序已退出")
    except Exception as e:
        log.error(f"程序异常: {e}", exc_info=True)
        print(f"\n✗ 程序异常: {e}")
