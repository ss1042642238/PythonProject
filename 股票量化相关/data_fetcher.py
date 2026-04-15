"""
股票量化交易软件 - 数据获取模块
支持全市场股票数据自动抓取
"""
import pandas as pd
import numpy as np
import akshare as ak
import tushare as ts
from datetime import datetime, timedelta
import time
import logging
import os
from typing import List, Dict, Optional
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from .config import DATA_DIR, STOCK_DATA_DIR, CACHE_DIR, DATA_SOURCES

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataFetcher:
    """股票数据获取类"""
    
    def __init__(self, use_akshare: bool = True):
        """
        初始化数据获取器
        
        Args:
            use_akshare: 是否使用AkShare作为数据源(推荐)
        """
        self.use_akshare = use_akshare
        self.cache_enabled = True
        
        if not use_akshare:
            # 初始化Tushare
            self.pro = ts.pro_api(DATA_SOURCES['tushare']['token'])
        
        logger.info(f"数据获取器初始化完成, 使用数据源: {'AkShare' if use_akshare else 'Tushare'}")
    
    def get_stock_list(self, market: str = 'A股') -> pd.DataFrame:
        """
        获取股票列表
        
        Args:
            market: 市场类型 ('A股', '港股', '美股')
            
        Returns:
            股票列表DataFrame
        """
        logger.info(f"正在获取{market}股票列表...")
        
        try:
            if self.use_akshare:
                if market == 'A股':
                    df = ak.stock_zh_a_spot_em()
                    df = df[['代码', '名称', '最新价', '涨跌幅', '成交量', '成交额', 
                            '市盈率-动态', '市净率', '总市值', '流通市值']]
                    df.rename(columns={
                        '代码': 'ts_code',
                        '名称': 'name',
                        '最新价': 'price',
                        '涨跌幅': 'change_pct',
                        '成交量': 'volume',
                        '成交额': 'amount',
                        '市盈率-动态': 'pe',
                        '市净率': 'pb',
                        '总市值': 'total_mv',
                        '流通市值': 'circ_mv'
                    }, inplace=True)
                else:
                    raise ValueError(f"AkShare暂不支持{market}市场")
            else:
                if market == 'A股':
                    df = self.pro.stock_basic(exchange='', list_status='L',
                                             fields='ts_code,symbol,name,area,industry,market,list_date')
                else:
                    raise ValueError(f"Tushare暂不支持{market}市场")
            
            logger.info(f"成功获取{len(df)}只股票信息")
            return df
            
        except Exception as e:
            logger.error(f"获取股票列表失败: {e}")
            raise
    
    def get_stock_info(self, ts_code: str) -> Dict:
        """
        获取单个股票的基本信息
        
        Args:
            ts_code: 股票代码
            
        Returns:
            股票信息字典
        """
        try:
            if self.use_akshare:
                info = ak.stock_individual_info_em(symbol=ts_code)
                return info.set_index('item')['value'].to_dict()
            else:
                basic = self.pro.stock_basic(ts_code=ts_code)
                return basic.iloc[0].to_dict()
        except Exception as e:
            logger.warning(f"获取股票{ts_code}信息失败: {e}")
            return {}
    
    def get_stock_daily_data(self, ts_code: str, 
                            start_date: Optional[str] = None,
                            end_date: Optional[str] = None,
                            adjust: str = 'qfq') -> pd.DataFrame:
        """
        获取股票日线数据
        
        Args:
            ts_code: 股票代码
            start_date: 开始日期 (格式: '20230101')
            end_date: 结束日期
            adjust: 复权类型 ('qfq'-前复权, 'hfq'-后复权, ''-不复权)
            
        Returns:
            日线数据DataFrame
        """
        # 设置默认日期
        if end_date is None:
            end_date = datetime.now().strftime('%Y%m%d')
        if start_date is None:
            start_date = (datetime.now() - timedelta(days=365)).strftime('%Y%m%d')
        
        # 检查缓存
        cache_file = os.path.join(CACHE_DIR, f'{ts_code}_{start_date}_{end_date}_{adjust}.csv')
        if self.cache_enabled and os.path.exists(cache_file):
            cache_time = datetime.fromtimestamp(os.path.getmtime(cache_file))
            if (datetime.now() - cache_time).days < 1:  # 缓存1天有效
                logger.debug(f"从缓存读取{ts_code}数据")
                return pd.read_csv(cache_file, index_col=0, parse_dates=True)
        
        try:
            if self.use_akshare:
                df = ak.stock_zh_a_daily(symbol=ts_code, start_date=start_date, 
                                        end_date=end_date, adjust=adjust)
                if df.empty:
                    logger.warning(f"未获取到{ts_code}的数据")
                    return pd.DataFrame()
                
                df.rename(columns={
                    'open': 'open',
                    'high': 'high',
                    'low': 'low',
                    'close': 'close',
                    'volume': 'volume',
                    'amount': 'amount',
                    'turnover': 'turnover'
                }, inplace=True)
            else:
                df = self.pro.daily(ts_code=ts_code, start_date=start_date, end_date=end_date)
                if adjust == 'qfq':
                    qfq_df = self.pro.daily_basic(ts_code=ts_code, 
                                                 start_date=start_date, 
                                                 end_date=end_date,
                                                 fields='ts_code,trade_date,close,adj_factor')
                    if not qfq_df.empty:
                        df = df.merge(qfq_df[['trade_date', 'adj_factor']], 
                                     left_on='trade_date', right_on='trade_date')
                        df['adj_close'] = df['close'] * df['adj_factor']
            
            if not df.empty:
                df.index = pd.to_datetime(df.index)
                
                # 保存缓存
                if self.cache_enabled:
                    df.to_csv(cache_file)
                
                logger.debug(f"成功获取{ts_code}数据, 共{len(df)}条")
                
            return df
            
        except Exception as e:
            logger.error(f"获取{ts_code}日线数据失败: {e}")
            return pd.DataFrame()
    
    def get_stock_financial_data(self, ts_code: str) -> pd.DataFrame:
        """
        获取股票财务数据
        
        Args:
            ts_code: 股票代码
            
        Returns:
            财务数据DataFrame
        """
        try:
            if self.use_akshare:
                # 获取主要财务指标
                df = ak.stock_financial_analysis_indicator(symbol=ts_code)
                if df.empty:
                    logger.warning(f"未获取到{ts_code}的财务数据")
                    return pd.DataFrame()
                
                df.rename(columns={
                    '日期': 'end_date',
                    '净资产收益率': 'roe',
                    '净利润增长率': 'profit_growth',
                    '营业收入增长率': 'revenue_growth',
                    '资产负债率': 'debt_ratio',
                    '流动比率': 'current_ratio',
                    '速动比率': 'quick_ratio',
                    '每股收益': 'eps',
                    '每股净资产': 'bps'
                }, inplace=True)
            else:
                df = self.pro.fina_indicator(ts_code=ts_code)
            
            if not df.empty:
                logger.debug(f"成功获取{ts_code}财务数据")
            return df
            
        except Exception as e:
            logger.warning(f"获取{ts_code}财务数据失败: {e}")
            return pd.DataFrame()
    
    def get_stock_industry(self, ts_code: str) -> str:
        """
        获取股票所属行业
        
        Args:
            ts_code: 股票代码
            
        Returns:
            行业名称
        """
        try:
            if self.use_akshare:
                df = ak.stock_board_industry_name_em()
                # 这里需要进一步匹配
                return "未分类"
            else:
                basic = self.pro.stock_basic(ts_code=ts_code)
                if not basic.empty:
                    return basic.iloc[0]['industry']
            return "未分类"
        except Exception as e:
            logger.warning(f"获取{ts_code}行业信息失败: {e}")
            return "未分类"
    
    def batch_get_stock_data(self, ts_codes: List[str], 
                            start_date: str = None,
                            end_date: str = None,
                            max_workers: int = 5) -> Dict[str, pd.DataFrame]:
        """
        批量获取股票数据
        
        Args:
            ts_codes: 股票代码列表
            start_date: 开始日期
            end_date: 结束日期
            max_workers: 最大并发数
            
        Returns:
            股票数据字典 {ts_code: DataFrame}
        """
        logger.info(f"开始批量获取{len(ts_codes)}只股票数据...")
        results = {}
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_code = {
                executor.submit(self.get_stock_daily_data, code, start_date, end_date): code
                for code in ts_codes
            }
            
            for future in as_completed(future_to_code):
                code = future_to_code[future]
                try:
                    data = future.result()
                    if not data.empty:
                        results[code] = data
                        logger.debug(f"成功获取{code}数据")
                except Exception as e:
                    logger.error(f"获取{code}数据失败: {e}")
        
        logger.info(f"批量获取完成, 成功{len(results)}/{len(ts_codes)}只股票")
        return results
    
    def get_index_data(self, index_code: str = '000001', 
                      start_date: str = None,
                      end_date: str = None) -> pd.DataFrame:
        """
        获取指数数据
        
        Args:
            index_code: 指数代码
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            指数数据DataFrame
        """
        if end_date is None:
            end_date = datetime.now().strftime('%Y%m%d')
        if start_date is None:
            start_date = (datetime.now() - timedelta(days=365)).strftime('%Y%m%d')
        
        try:
            if self.use_akshare:
                df = ak.stock_zh_index_daily(symbol=f'sh{index_code}')
                return df
            else:
                df = self.pro.index_daily(ts_code=index_code, 
                                         start_date=start_date, 
                                         end_date=end_date)
                return df
        except Exception as e:
            logger.error(f"获取指数{index_code}数据失败: {e}")
            return pd.DataFrame()
    
    def get_market_data(self, save: bool = True) -> pd.DataFrame:
        """
        获取全市场实时数据
        
        Args:
            save: 是否保存到文件
            
        Returns:
            全市场数据DataFrame
        """
        logger.info("正在获取全市场实时数据...")
        
        try:
            if self.use_akshare:
                df = ak.stock_zh_a_spot_em()
                
                if save:
                    file_path = os.path.join(STOCK_DATA_DIR, 
                                            f'market_data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')
                    df.to_csv(file_path, index=False, encoding='utf-8-sig')
                    logger.info(f"市场数据已保存至: {file_path}")
                
                logger.info(f"成功获取全市场数据, 共{len(df)}只股票")
                return df
            else:
                raise NotImplementedError("Tushare暂不支持全市场实时数据")
                
        except Exception as e:
            logger.error(f"获取全市场数据失败: {e}")
            raise
    
    def save_data_to_file(self, data: pd.DataFrame, filename: str):
        """
        保存数据到文件
        
        Args:
            data: 数据DataFrame
            filename: 文件名
        """
        file_path = os.path.join(STOCK_DATA_DIR, filename)
        data.to_csv(file_path, index=False, encoding='utf-8-sig')
        logger.info(f"数据已保存至: {file_path}")
    
    def load_data_from_file(self, filename: str) -> pd.DataFrame:
        """
        从文件加载数据
        
        Args:
            filename: 文件名
            
        Returns:
            数据DataFrame
        """
        file_path = os.path.join(STOCK_DATA_DIR, filename)
        if os.path.exists(file_path):
            data = pd.read_csv(file_path, encoding='utf-8-sig')
            logger.info(f"从文件加载数据: {file_path}")
            return data
        else:
            logger.warning(f"文件不存在: {file_path}")
            return pd.DataFrame()


class DataUpdater:
    """数据更新管理类"""
    
    def __init__(self, fetcher: DataFetcher):
        self.fetcher = fetcher
        self.last_update_time = None
    
    def update_all_stocks(self, top_n: int = 100):
        """
        更新所有股票数据
        
        Args:
            top_n: 只更新前N只股票(测试用)
        """
        logger.info("开始更新全市场股票数据...")
        
        # 获取股票列表
        stock_list = self.fetcher.get_stock_list()
        
        if top_n > 0:
            stock_list = stock_list.head(top_n)
            logger.info(f"测试模式: 仅更新前{top_n}只股票")
        
        # 批量获取数据
        ts_codes = stock_list['ts_code'].tolist()
        
        # 获取近期数据(最近3个月)
        start_date = (datetime.now() - timedelta(days=90)).strftime('%Y%m%d')
        end_date = datetime.now().strftime('%Y%m%d')
        
        results = self.fetcher.batch_get_stock_data(ts_codes, start_date, end_date)
        
        # 保存数据
        for ts_code, data in results.items():
            self.fetcher.save_data_to_file(data, f'{ts_code}_daily.csv')
        
        self.last_update_time = datetime.now()
        logger.info(f"数据更新完成, 共更新{len(results)}只股票, 更新时间: {self.last_update_time}")
        
        return results
    
    def check_update_needed(self) -> bool:
        """
        检查是否需要更新数据
        
        Returns:
            是否需要更新
        """
        if self.last_update_time is None:
            return True
        
        hours_since_update = (datetime.now() - self.last_update_time).total_seconds() / 3600
        return hours_since_update >= 24  # 超过24小时需要更新
