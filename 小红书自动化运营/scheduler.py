"""
定时任务调度器
"""
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import random
from pathlib import Path
from utils.logger import log
from utils.cookie_pool import cookie_pool
from utils.proxy_pool import proxy_pool
from config import SCHEDULER_CONFIG, TRACK_INFO


class TaskScheduler:
    """任务调度器"""

    def __init__(self):
        """初始化调度器"""
        self.scheduler = BlockingScheduler()
        self.setup_jobs()
        log.info("任务调度器初始化完成")

    def setup_jobs(self):
        """配置所有定时任务"""
        # 1. 数据采集任务
        self.setup_crawler_job()

        # 2. 内容改写任务
        self.setup_rewriter_job()

        # 3. 自动发布任务
        self.setup_publisher_job()

    def setup_crawler_job(self):
        """配置数据采集任务"""
        config = SCHEDULER_CONFIG['crawler']

        self.scheduler.add_job(
            func=self.run_crawler_task,
            trigger=IntervalTrigger(hours=config['hours']),
            id='crawler_job',
            name=config['description'],
            max_instances=1,
            replace_existing=True
        )

        log.info(f"数据采集任务已配置: 每{config['hours']}小时执行一次")

    def setup_rewriter_job(self):
        """配置内容改写任务"""
        config = SCHEDULER_CONFIG['rewriter']

        for hour in config['hours'].split(','):
            self.scheduler.add_job(
                func=self.run_rewriter_task,
                trigger=CronTrigger(hour=int(hour), minute=config['minute']),
                id=f'rewriter_job_{hour}',
                name=config['description'],
                max_instances=1,
                replace_existing=True
            )

        log.info(f"内容改写任务已配置: 每天{config['hours']}点执行")

    def setup_publisher_job(self):
        """配置自动发布任务"""
        config = SCHEDULER_CONFIG['publisher']

        # 每个时段添加一个任务,分钟数随机化
        for hour in config['hours'].split(','):
            random_minute = random.randint(0, 59)

            self.scheduler.add_job(
                func=self.run_publisher_task,
                trigger=CronTrigger(hour=int(hour), minute=random_minute),
                id=f'publisher_job_{hour}_{random_minute}',
                name=config['description'],
                max_instances=1,
                replace_existing=True
            )

        log.info(f"自动发布任务已配置: 每天{config['hours']}点执行 (分钟随机)")

    def run_crawler_task(self):
        """执行数据采集任务"""
        log.info("=" * 60)
        log.info("开始执行数据采集任务")
        log.info("=" * 60)

        try:
            # 导入爬虫模块
            from xiaohongshu_crawler import XiaohongshuCrawler

            # 创建爬虫实例
            crawler = XiaohongshuCrawler()

            # 随机选择关键词
            keyword = random.choice(TRACK_INFO['keywords'])
            log.info(f"选择关键词: {keyword}")

            # 抓取爆款内容
            hot_notes = crawler.crawl_hot_notes(keyword, max_count=50)

            if hot_notes:
                # 导出Excel
                filename = f"爆款内容_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                crawler.export_to_excel(hot_notes, filename)

                log.info(f"数据采集任务完成,共抓取 {len(hot_notes)} 条爆款内容")
            else:
                log.warning("未抓取到任何内容")

        except Exception as e:
            log.error(f"数据采集任务执行失败: {e}", exc_info=True)

        log.info("=" * 60)
        log.info("数据采集任务结束")
        log.info("=" * 60)

    def run_rewriter_task(self):
        """执行内容改写任务"""
        log.info("=" * 60)
        log.info("开始执行内容改写任务")
        log.info("=" * 60)

        try:
            # 导入改写模块
            from content_rewriter import ContentRewriter
            from xiaohongshu_crawler import XiaohongshuCrawler

            # 创建改写器
            rewriter = ContentRewriter()

            # 创建爬虫实例,获取最新数据
            crawler = XiaohongshuCrawler()
            hot_notes = crawler.crawl_hot_notes(max_count=20)

            if hot_notes:
                # 批量生成内容
                generated_notes = rewriter.batch_generate(hot_notes, count=10)

                if generated_notes:
                    # 保存到数据库 (TODO: 实现数据库操作)
                    log.info(f"内容改写任务完成,共生成 {len(generated_notes)} 条内容")

                    # TODO: 将生成的内容保存到数据库
                    # self._save_to_database(generated_notes)
                else:
                    log.warning("未生成任何内容 (原创度不足)")
            else:
                log.warning("没有可用数据源,无法生成内容")

        except Exception as e:
            log.error(f"内容改写任务执行失败: {e}", exc_info=True)

        log.info("=" * 60)
        log.info("内容改写任务结束")
        log.info("=" * 60)

    def run_publisher_task(self):
        """执行自动发布任务"""
        log.info("=" * 60)
        log.info("开始执行自动发布任务")
        log.info("=" * 60)

        try:
            # 导入发布模块
            from auto_publisher import AutoPublisher

            # 创建发布器
            publisher = AutoPublisher()

            # 登录
            if publisher.login():
                # 获取待发布内容 (TODO: 从数据库获取)
                # notes = self._get_pending_notes()

                # 模拟发布 (TODO: 实际发布)
                log.info("准备发布内容...")

                # TODO: 发布内容
                # for note in notes:
                #     publisher.publish_note(note)
                #     time.sleep(60)  # 间隔1分钟

                log.info("自动发布任务完成")
            else:
                log.error("登录失败,无法发布内容")

        except Exception as e:
            log.error(f"自动发布任务执行失败: {e}", exc_info=True)

        log.info("=" * 60)
        log.info("自动发布任务结束")
        log.info("=" * 60)

    def start(self):
        """启动调度器"""
        log.info("任务调度器启动")
        log.info("=" * 60)

        # 打印所有任务
        jobs = self.scheduler.get_jobs()
        log.info(f"当前配置的任务数量: {len(jobs)}")

        for job in jobs:
            log.info(f"  - {job.name}: {job.next_run_time}")

        log.info("=" * 60)
        log.info("调度器运行中...按 Ctrl+C 停止")
        log.info("=" * 60)

        try:
            self.scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            log.info("调度器已停止")
            self.scheduler.shutdown()

    def stop(self):
        """停止调度器"""
        log.info("正在停止调度器...")
        self.scheduler.shutdown()
        log.info("调度器已停止")

    def run_once(self, job_type: str = 'all'):
        """
        手动执行一次任务 (用于测试)

        Args:
            job_type: 任务类型 (crawler/rewriter/publisher/all)
        """
        log.info(f"手动执行任务: {job_type}")

        if job_type in ['crawler', 'all']:
            self.run_crawler_task()

        if job_type in ['rewriter', 'all']:
            self.run_rewriter_task()

        if job_type in ['publisher', 'all']:
            self.run_publisher_task()

        log.info("手动任务执行完成")


# 测试代码
if __name__ == '__main__':
    import sys

    scheduler = TaskScheduler()

    # 如果传入参数,执行一次任务
    if len(sys.argv) > 1:
        job_type = sys.argv[1]
        scheduler.run_once(job_type)
    else:
        # 否则启动调度器
        scheduler.start()
