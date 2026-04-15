"""
股票量化交易软件 - 定时任务调度模块
支持数据定时更新、推荐自动生成
"""
import schedule
import time
import logging
from datetime import datetime
from typing import Optional
import threading

from .data_fetcher import DataFetcher, DataUpdater
from .stock_recommender import StockRecommender
from .config import UPDATE_CONFIG

logger = logging.getLogger(__name__)


class TaskScheduler:
    """任务调度器"""
    
    def __init__(self, fetcher: DataFetcher, recommender: StockRecommender):
        """
        初始化调度器
        
        Args:
            fetcher: 数据获取器
            recommender: 推荐引擎
        """
        self.fetcher = fetcher
        self.recommender = recommender
        self.updater = DataUpdater(fetcher)
        self.running = False
        self.thread: Optional[threading.Thread] = None
        
        logger.info("任务调度器初始化完成")
    
    def update_market_data(self):
        """更新市场数据"""
        try:
            logger.info("="*60)
            logger.info("【定时任务】开始更新市场数据")
            logger.info(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            logger.info("="*60)
            
            market_data = self.fetcher.get_market_data(save=True)
            logger.info(f"成功更新{len(market_data)}只股票数据")
            
            logger.info("市场数据更新完成")
            
        except Exception as e:
            logger.error(f"更新市场数据失败: {e}")
    
    def generate_daily_recommendations(self):
        """生成每日推荐"""
        try:
            logger.info("="*60)
            logger.info("【定时任务】开始生成每日推荐")
            logger.info(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            logger.info("="*60)
            
            stock_scores, report = self.recommender.get_full_market_recommendations(
                update_data=False,
                top_n=50
            )
            
            detailed_report = self.recommender.generate_detailed_report(stock_scores, report, save=True)
            
            logger.info(f"成功生成{len(stock_scores)}只股票推荐")
            logger.info("每日推荐生成完成")
            
        except Exception as e:
            logger.error(f"生成每日推荐失败: {e}")
    
    def schedule_tasks(self):
        """配置定时任务"""
        update_time = UPDATE_CONFIG.get('update_time', '15:30')
        
        # 每日收盘后更新数据
        schedule.every().day.at(update_time).do(self.update_market_data)
        
        # 每日收盘后生成推荐
        schedule.every().day.at(update_time).do(self.generate_daily_recommendations).tag('recommend')
        
        logger.info(f"定时任务配置完成:")
        logger.info(f"  - 数据更新时间: 每天 {update_time}")
        logger.info(f"  - 推荐生成时间: 每天 {update_time}")
    
    def start(self):
        """启动调度器"""
        if self.running:
            logger.warning("调度器已经在运行中")
            return
        
        self.running = True
        self.schedule_tasks()
        
        # 在独立线程中运行调度器
        self.thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.thread.start()
        
        logger.info("任务调度器已启动")
    
    def _run_scheduler(self):
        """运行调度器循环"""
        while self.running:
            try:
                schedule.run_pending()
                time.sleep(60)  # 每分钟检查一次
            except Exception as e:
                logger.error(f"调度器运行出错: {e}")
                time.sleep(60)
    
    def stop(self):
        """停止调度器"""
        logger.info("正在停止任务调度器...")
        self.running = False
        
        if self.thread:
            self.thread.join(timeout=5)
        
        schedule.clear()
        logger.info("任务调度器已停止")
    
    def run_task_now(self, task_name: str):
        """立即运行指定任务
        
        Args:
            task_name: 任务名称 ('update_data', 'generate_recommendations')
        """
        logger.info(f"立即执行任务: {task_name}")
        
        if task_name == 'update_data':
            self.update_market_data()
        elif task_name == 'generate_recommendations':
            self.generate_daily_recommendations()
        else:
            logger.warning(f"未知的任务名称: {task_name}")


def run_scheduler_demo():
    """运行调度器演示"""
    # 初始化组件
    fetcher = DataFetcher(use_akshare=True)
    recommender = StockRecommender(fetcher)
    scheduler = TaskScheduler(fetcher, recommender)
    
    # 启动调度器
    scheduler.start()
    
    print("任务调度器已启动,按Ctrl+C停止")
    
    try:
        # 保持主线程运行
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n正在停止调度器...")
        scheduler.stop()
        print("调度器已停止")


if __name__ == '__main__':
    run_scheduler_demo()
