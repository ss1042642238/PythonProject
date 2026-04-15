"""
股票量化交易软件 - 股票推荐引擎
实现全市场股票推荐、Top50排名、详细数据支撑
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple
import logging
from datetime import datetime
from .data_fetcher import DataFetcher
from .stock_screening import StockScreening, IndustryAnalyzer, StockScore
from .config import SCREENING_CONFIG, RECOMMENDATION_CONFIG, RESULTS_DIR

logger = logging.getLogger(__name__)


class StockRecommender:
    """股票推荐引擎"""
    
    def __init__(self, fetcher: DataFetcher):
        """
        初始化推荐引擎
        
        Args:
            fetcher: 数据获取器
        """
        self.fetcher = fetcher
        self.screening = StockScreening(
            weight_technical=RECOMMENDATION_CONFIG['weight_technical'],
            weight_fundamental=RECOMMENDATION_CONFIG['weight_fundamental'],
            weight_sentiment=RECOMMENDATION_CONFIG['weight_sentiment'],
            weight_momentum=RECOMMENDATION_CONFIG['weight_momentum']
        )
        self.industry_analyzer = IndustryAnalyzer()
        
        logger.info("股票推荐引擎初始化完成")
    
    def get_full_market_recommendations(self, 
                                       update_data: bool = False,
                                       top_n: int = 50) -> Tuple[List[StockScore], Dict]:
        """
        获取全市场股票推荐
        
        Args:
            update_data: 是否更新数据
            top_n: 推荐数量
            
        Returns:
            (推荐股票列表, 推荐报告字典)
        """
        logger.info("="*60)
        logger.info("开始生成全市场股票推荐")
        logger.info("="*60)
        
        report = {
            'generate_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_stocks': 0,
            'screened_stocks': 0,
            'analyzed_stocks': 0,
            'recommended_stocks': top_n,
            'top_industries': [],
            'market_overview': {}
        }
        
        # 步骤1: 获取全市场数据
        logger.info("\n【步骤1】获取全市场股票数据...")
        try:
            if update_data:
                market_data = self.fetcher.get_market_data(save=True)
            else:
                market_data = self.fetcher.get_market_data(save=False)
            
            report['total_stocks'] = len(market_data)
            logger.info(f"获取到{len(market_data)}只股票")
            
        except Exception as e:
            logger.error(f"获取市场数据失败: {e}")
            return [], report
        
        # 步骤2: 基础筛选
        logger.info("\n【步骤2】执行基础筛选...")
        filtered_stocks = self.screening.screen_stocks_by_criteria(
            stock_list=market_data,
            min_market_cap=SCREENING_CONFIG['min_market_cap'],
            max_pe=100,
            min_pe=0,
            exclude_st=SCREENING_CONFIG['max_st']
        )
        
        report['screened_stocks'] = len(filtered_stocks)
        logger.info(f"筛选后剩余{len(filtered_stocks)}只股票")
        
        if len(filtered_stocks) == 0:
            logger.warning("没有股票通过基础筛选")
            return [], report
        
        # 步骤3: 行业分析
        logger.info("\n【步骤3】行业分析...")
        industry_stats = self.industry_analyzer.analyze_industry_performance(filtered_stocks)
        top_industries = self.industry_analyzer.get_best_industries(industry_stats, top_n=5)
        
        report['top_industries'] = top_industries
        report['market_overview'] = {
            'best_industry': top_industries[0] if top_industries else '无',
            'avg_change': industry_stats.iloc[0]['avg_change'] if not industry_stats.empty else 0
        }
        
        logger.info(f"表现最好的行业: {', '.join(top_industries)}")
        
        # 步骤4: 限制分析数量(避免数据量过大)
        max_analyze = min(len(filtered_stocks), 200)  # 最多分析200只
        analyze_stocks = filtered_stocks.head(max_analyze)
        logger.info(f"\n【步骤4】开始详细分析{len(analyze_stocks)}只股票...")
        
        # 步骤5: 批量获取数据
        logger.info("正在获取日线数据...")
        ts_codes = analyze_stocks['ts_code'].tolist()
        
        # 设置日期范围(最近3个月)
        start_date = (datetime.now() - pd.Timedelta(days=90)).strftime('%Y%m%d')
        end_date = datetime.now().strftime('%Y%m%d')
        
        daily_data_dict = self.fetcher.batch_get_stock_data(
            ts_codes=ts_codes[:100],  # 限制数量
            start_date=start_date,
            end_date=end_date,
            max_workers=5
        )
        
        logger.info(f"成功获取{len(daily_data_dict)}只股票的日线数据")
        
        # 步骤6: 获取财务数据(可选)
        financial_data_dict = {}
        logger.info("正在获取财务数据...")
        for ts_code in ts_codes[:50]:  # 限制财务数据获取数量
            financial_data = self.fetcher.get_stock_financial_data(ts_code)
            if not financial_data.empty:
                financial_data_dict[ts_code] = financial_data
        
        logger.info(f"成功获取{len(financial_data_dict)}只股票的财务数据")
        
        # 步骤7: 按行业排名
        logger.info("\n【步骤5】按行业计算评分并排名...")
        industry_rankings = self.screening.rank_stocks_by_industry(
            stock_list=analyze_stocks,
            daily_data_dict=daily_data_dict,
            financial_data_dict=financial_data_dict,
            top_per_industry=SCREENING_CONFIG['top_n_per_industry']
        )
        
        # 步骤8: 获取全市场Top N
        logger.info(f"\n【步骤6】筛选全市场前{top_n}名...")
        top_stocks = self.screening.get_top_overall(
            industry_rankings=industry_rankings,
            top_n=top_n
        )
        
        report['analyzed_stocks'] = len(analyze_stocks)
        
        logger.info("\n" + "="*60)
        logger.info("推荐生成完成!")
        logger.info("="*60)
        
        return top_stocks, report
    
    def generate_detailed_report(self, stock_scores: List[StockScore], 
                                report: Dict,
                                save: bool = True) -> Dict:
        """
        生成详细的推荐报告
        
        Args:
            stock_scores: 股票评分列表
            report: 基础报告
            save: 是否保存报告
            
        Returns:
            详细报告字典
        """
        logger.info("\n生成详细推荐报告...")
        
        detailed_report = {
            'summary': report,
            'top_10': [],
            'by_industry': {},
            'top_per_industry': {}
        }
        
        # Top 10详细分析
        for i, score in enumerate(stock_scores[:10], 1):
            detailed_report['top_10'].append({
                'rank': i,
                'ts_code': score.ts_code,
                'name': score.name,
                'industry': score.industry,
                'total_score': score.total_score,
                'technical_score': score.technical_score,
                'fundamental_score': score.fundamental_score,
                'sentiment_score': score.sentiment_score,
                'momentum_score': score.momentum_score,
                'price': score.price,
                'change_pct': score.change_pct,
                'pe': score.pe,
                'pb': score.pb,
                'market_cap': score.market_cap,
                'recommendation': self._get_recommendation_level(score.total_score)
            })
        
        # 按行业汇总
        industry_groups = {}
        for score in stock_scores:
            if score.industry not in industry_groups:
                industry_groups[score.industry] = []
            industry_groups[score.industry].append(score)
        
        for industry, scores in industry_groups.items():
            detailed_report['by_industry'][industry] = {
                'count': len(scores),
                'avg_score': round(np.mean([s.total_score for s in scores]), 2),
                'top_stocks': [
                    {'name': s.name, 'score': s.total_score} 
                    for s in scores[:3]
                ]
            }
        
        # 保存报告
        if save:
            self._save_report(detailed_report, stock_scores)
        
        return detailed_report
    
    def _get_recommendation_level(self, score: float) -> str:
        """
        根据评分获取推荐等级
        
        Args:
            score: 综合评分
            
        Returns:
            推荐等级
        """
        if score >= 85:
            return "强烈推荐"
        elif score >= 75:
            return "推荐"
        elif score >= 65:
            return "一般推荐"
        elif score >= 55:
            return "中性"
        else:
            return "不推荐"
    
    def _save_report(self, report: Dict, stock_scores: List[StockScore]):
        """
        保存报告到文件
        
        Args:
            report: 报告字典
            stock_scores: 股票评分列表
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # 保存CSV
        df = self.screening.convert_scores_to_dataframe(stock_scores)
        csv_file = f'{RESULTS_DIR}/recommendations_{timestamp}.csv'
        df.to_csv(csv_file, index=False, encoding='utf-8-sig')
        logger.info(f"推荐列表已保存: {csv_file}")
        
        # 保存Excel(带格式)
        excel_file = f'{RESULTS_DIR}/recommendations_{timestamp}.xlsx'
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='推荐列表', index=False)
            
            # 添加汇总信息
            summary_data = {
                '项目': ['生成时间', '推荐数量', '最高分', '平均分', '最低分'],
                '值': [
                    report['summary']['generate_time'],
                    len(stock_scores),
                    stock_scores[0].total_score if stock_scores else 0,
                    round(np.mean([s.total_score for s in stock_scores]), 2) if stock_scores else 0,
                    stock_scores[-1].total_score if stock_scores else 0
                ]
            }
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='汇总', index=False)
        
        logger.info(f"Excel报告已保存: {excel_file}")
    
    def get_stock_detailed_analysis(self, ts_code: str) -> Dict:
        """
        获取单个股票的详细分析
        
        Args:
            ts_code: 股票代码
            
        Returns:
            详细分析字典
        """
        logger.info(f"获取{ts_code}的详细分析...")
        
        analysis = {
            'ts_code': ts_code,
            'basic_info': {},
            'technical_indicators': {},
            'fundamental_indicators': {},
            'recent_performance': {},
            'recommendation': ''
        }
        
        try:
            # 基本信息
            stock_list = self.fetcher.get_stock_list()
            stock_info = stock_list[stock_list['ts_code'] == ts_code]
            if not stock_info.empty:
                analysis['basic_info'] = stock_info.iloc[0].to_dict()
            
            # 日线数据
            daily_data = self.fetcher.get_stock_daily_data(ts_code)
            if not daily_data.empty:
                # 计算技术指标
                analysis['technical_indicators'] = self._calculate_indicators(daily_data)
                
                # 近期表现
                analysis['recent_performance'] = {
                    'price_1d': daily_data['close'].iloc[-1],
                    'change_1d': (daily_data['close'].iloc[-1] / daily_data['close'].iloc[-2] - 1) * 100,
                    'change_5d': (daily_data['close'].iloc[-1] / daily_data['close'].iloc[-5] - 1) * 100 if len(daily_data) >= 5 else 0,
                    'change_20d': (daily_data['close'].iloc[-1] / daily_data['close'].iloc[-20] - 1) * 100 if len(daily_data) >= 20 else 0,
                    'high_20d': daily_data['high'].tail(20).max(),
                    'low_20d': daily_data['low'].tail(20).min(),
                    'avg_volume_5d': daily_data['volume'].tail(5).mean(),
                    'avg_volume_20d': daily_data['volume'].tail(20).mean()
                }
            
            # 财务数据
            financial_data = self.fetcher.get_stock_financial_data(ts_code)
            if not financial_data.empty:
                analysis['fundamental_indicators'] = financial_data.iloc[0].to_dict()
        
        except Exception as e:
            logger.error(f"获取{ts_code}详细分析失败: {e}")
        
        return analysis
    
    def _calculate_indicators(self, data: pd.DataFrame) -> Dict:
        """
        计算技术指标
        
        Args:
            data: 日线数据
            
        Returns:
            技术指标字典
        """
        indicators = {}
        
        try:
            # 移动平均线
            indicators['ma5'] = data['close'].rolling(5).mean().iloc[-1]
            indicators['ma10'] = data['close'].rolling(10).mean().iloc[-1]
            indicators['ma20'] = data['close'].rolling(20).mean().iloc[-1]
            
            # RSI
            delta = data['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
            rs = gain / loss
            indicators['rsi'] = 100 - (100 / (1 + rs))
            
            # MACD
            ema12 = data['close'].ewm(span=12).mean()
            ema26 = data['close'].ewm(span=26).mean()
            indicators['macd'] = (ema12 - ema26).iloc[-1]
            indicators['macd_signal'] = (indicators['macd'].ewm(span=9).mean()).iloc[-1]
            
            # 布林带
            indicators['bb_middle'] = data['close'].rolling(20).mean().iloc[-1]
            bb_std = data['close'].rolling(20).std().iloc[-1]
            indicators['bb_upper'] = indicators['bb_middle'] + 2 * bb_std
            indicators['bb_lower'] = indicators['bb_middle'] - 2 * bb_std
            
        except Exception as e:
            logger.warning(f"计算技术指标失败: {e}")
        
        return indicators
    
    def print_recommendations(self, stock_scores: List[StockScore], top_n: int = 20):
        """
        打印推荐结果
        
        Args:
            stock_scores: 股票评分列表
            top_n: 显示前N名
        """
        print("\n" + "="*80)
        print(f"股票推荐 TOP {min(top_n, len(stock_scores))}".center(80))
        print("="*80)
        
        print(f"{'排名':<6}{'代码':<10}{'名称':<10}{'行业':<15}{'综合分':<8}{'技术面':<8}{'基本面':<8}"
              f"{'情绪面':<8}{'动量':<8}{'价格':<10}{'涨跌幅':<8}")
        print("-"*80)
        
        for i, score in enumerate(stock_scores[:top_n], 1):
            print(f"{i:<6}{score.ts_code:<10}{score.name:<10}{score.industry:<15}"
                  f"{score.total_score:<8.2f}{score.technical_score:<8.2f}{score.fundamental_score:<8.2f}"
                  f"{score.sentiment_score:<8.2f}{score.momentum_score:<8.2f}{score.price:<10.2f}"
                  f"{score.change_pct:<8.2f}")
        
        print("="*80)
        print(f"\n推荐等级说明:")
        print("  85分以上: 强烈推荐")
        print("  75-85分: 推荐")
        print("  65-75分: 一般推荐")
        print("  55-65分: 中性")
        print("  55分以下: 不推荐")
        print("="*80)
