"""
股票量化交易软件 - 股票筛选模块
支持行业分类、多维度筛选、排名算法
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Tuple, Optional
import logging
from collections import defaultdict
from dataclasses import dataclass
from .config import SCREENING_CONFIG, INDICATOR_CONFIG, INDUSTRY_CLASSIFICATION

logger = logging.getLogger(__name__)


@dataclass
class StockScore:
    """股票评分数据类"""
    ts_code: str
    name: str
    industry: str
    technical_score: float
    fundamental_score: float
    sentiment_score: float
    momentum_score: float
    total_score: float
    price: float
    change_pct: float
    volume: float
    market_cap: float
    pe: float
    pb: float
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'ts_code': self.ts_code,
            'name': self.name,
            'industry': self.industry,
            'technical_score': self.technical_score,
            'fundamental_score': self.fundamental_score,
            'sentiment_score': self.sentiment_score,
            'momentum_score': self.momentum_score,
            'total_score': self.total_score,
            'price': self.price,
            'change_pct': self.change_pct,
            'volume': self.volume,
            'market_cap': self.market_cap,
            'pe': self.pe,
            'pb': self.pb
        }


class TechnicalScorer:
    """技术面评分器"""
    
    @staticmethod
    def calculate_technical_score(data: pd.DataFrame) -> float:
        """
        计算技术面评分 (0-100)
        
        Args:
            data: 股票日线数据
            
        Returns:
            技术面评分
        """
        if data is None or len(data) < 20:
            return 50.0
        
        scores = []
        
        try:
            # 1. 趋势评分 (基于移动平均线)
            if len(data) >= 20:
                price = data['close'].iloc[-1]
                ma5 = data['close'].rolling(5).mean().iloc[-1]
                ma10 = data['close'].rolling(10).mean().iloc[-1]
                ma20 = data['close'].rolling(20).mean().iloc[-1]
                
                # 价格在各均线之上得分较高
                trend_score = 0
                if price > ma5:
                    trend_score += 30
                if price > ma10:
                    trend_score += 30
                if price > ma20:
                    trend_score += 40
                scores.append(trend_score)
            
            # 2. 动量评分 (基于涨跌幅)
            if len(data) >= 5:
                change_5d = (data['close'].iloc[-1] / data['close'].iloc[-5] - 1) * 100
                change_10d = (data['close'].iloc[-1] / data['close'].iloc[-10] - 1) * 100 if len(data) >= 10 else 0
                
                # 涨幅适中给分过高
                momentum_score = 0
                if 0 <= change_5d <= 5:
                    momentum_score += 50
                elif 5 < change_5d <= 10:
                    momentum_score += 40
                elif -5 <= change_5d < 0:
                    momentum_score += 30
                else:
                    momentum_score += 10
                
                if 0 <= change_10d <= 10:
                    momentum_score += 50
                elif 10 < change_10d <= 20:
                    momentum_score += 40
                elif -10 <= change_10d < 0:
                    momentum_score += 30
                else:
                    momentum_score += 10
                
                scores.append(momentum_score / 2)
            
            # 3. 波动性评分 (波动适中较好)
            if len(data) >= 20:
                volatility = data['close'].pct_change().std() * np.sqrt(252)  # 年化波动率
                if 0.15 <= volatility <= 0.35:
                    vol_score = 80
                elif 0.35 < volatility <= 0.50:
                    vol_score = 60
                elif 0.10 <= volatility < 0.15:
                    vol_score = 70
                else:
                    vol_score = 40
                scores.append(vol_score)
            
            # 4. RSI评分
            if len(data) >= 14:
                delta = data['close'].diff()
                gain = (delta.where(delta > 0, 0)).rolling(14).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
                rs = gain / loss
                rsi = 100 - (100 / (1 + rs))
                
                rsi_value = rsi.iloc[-1]
                if not np.isnan(rsi_value):
                    if 30 <= rsi_value <= 50:
                        rsi_score = 80
                    elif 50 < rsi_value <= 70:
                        rsi_score = 60
                    elif 20 <= rsi_value < 30:
                        rsi_score = 70
                    else:
                        rsi_score = 30
                    scores.append(rsi_score)
            
            if scores:
                return np.mean(scores)
            return 50.0
            
        except Exception as e:
            logger.warning(f"技术面评分计算失败: {e}")
            return 50.0
    
    @staticmethod
    def calculate_momentum_score(data: pd.DataFrame) -> float:
        """
        计算动量评分
        
        Args:
            data: 股票日线数据
            
        Returns:
            动量评分
        """
        if data is None or len(data) < 10:
            return 50.0
        
        try:
            # 多周期收益率
            returns = []
            if len(data) >= 3:
                returns.append((data['close'].iloc[-1] / data['close'].iloc[-3] - 1) * 100)
            if len(data) >= 5:
                returns.append((data['close'].iloc[-1] / data['close'].iloc[-5] - 1) * 100)
            if len(data) >= 10:
                returns.append((data['close'].iloc[-1] / data['close'].iloc[-10] - 1) * 100)
            if len(data) >= 20:
                returns.append((data['close'].iloc[-1] / data['close'].iloc[-20] - 1) * 100)
            
            if not returns:
                return 50.0
            
            avg_return = np.mean(returns)
            
            # 动量评分
            if 0 <= avg_return <= 5:
                return 90.0
            elif 5 < avg_return <= 10:
                return 85.0
            elif -5 <= avg_return < 0:
                return 75.0
            elif 10 < avg_return <= 15:
                return 70.0
            elif 15 < avg_return <= 20:
                return 60.0
            elif avg_return > 20:
                return 50.0  # 过热
            else:
                return 40.0  # 过度下跌
                
        except Exception as e:
            logger.warning(f"动量评分计算失败: {e}")
            return 50.0


class FundamentalScorer:
    """基本面评分器"""
    
    @staticmethod
    def calculate_fundamental_score(stock_info: Dict, financial_data: pd.DataFrame = None) -> float:
        """
        计算基本面评分 (0-100)
        
        Args:
            stock_info: 股票基本信息
            financial_data: 财务数据
            
        Returns:
            基本面评分
        """
        scores = []
        
        try:
            # 1. 市盈率评分
            pe = stock_info.get('pe', 0)
            if pe > 0:
                if 10 <= pe <= 25:
                    pe_score = 90
                elif 25 < pe <= 35:
                    pe_score = 75
                elif 5 <= pe < 10:
                    pe_score = 80
                elif 35 < pe <= 50:
                    pe_score = 60
                else:
                    pe_score = 40
                scores.append(pe_score)
            
            # 2. 市净率评分
            pb = stock_info.get('pb', 0)
            if pb > 0:
                if 1 <= pb <= 3:
                    pb_score = 85
                elif 3 < pb <= 5:
                    pb_score = 70
                elif 0.5 <= pb < 1:
                    pb_score = 75
                elif pb > 5:
                    pb_score = 50
                else:
                    pb_score = 40
                scores.append(pb_score)
            
            # 3. 市值评分 (中等市值较稳健)
            market_cap = stock_info.get('total_mv', 0) / 10000  # 亿元
            if market_cap > 0:
                if 50 <= market_cap <= 500:
                    cap_score = 85
                elif 20 <= market_cap < 50:
                    cap_score = 75
                elif 500 < market_cap <= 1000:
                    cap_score = 80
                elif market_cap > 1000:
                    cap_score = 70
                elif 10 <= market_cap < 20:
                    cap_score = 65
                else:
                    cap_score = 40
                scores.append(cap_score)
            
            # 4. 财务指标评分
            if financial_data is not None and not financial_data.empty:
                latest = financial_data.iloc[0]
                
                # ROE评分
                roe = latest.get('roe', 0)
                if roe > 0:
                    if roe >= 15:
                        roe_score = 90
                    elif 10 <= roe < 15:
                        roe_score = 80
                    elif 5 <= roe < 10:
                        roe_score = 70
                    else:
                        roe_score = 50
                    scores.append(roe_score)
                
                # 营收增长率评分
                revenue_growth = latest.get('revenue_growth', 0)
                if revenue_growth > 0:
                    if 10 <= revenue_growth <= 30:
                        growth_score = 85
                    elif 5 <= revenue_growth < 10:
                        growth_score = 75
                    elif 30 < revenue_growth <= 50:
                        growth_score = 70
                    elif revenue_growth > 50:
                        growth_score = 60
                    else:
                        growth_score = 50
                    scores.append(growth_score)
            
            if scores:
                return np.mean(scores)
            return 50.0
            
        except Exception as e:
            logger.warning(f"基本面评分计算失败: {e}")
            return 50.0


class SentimentScorer:
    """情绪面评分器"""
    
    @staticmethod
    def calculate_sentiment_score(stock_info: Dict, market_data: pd.DataFrame = None) -> float:
        """
        计算情绪面评分 (0-100)
        
        Args:
            stock_info: 股票基本信息
            market_data: 市场数据
            
        Returns:
            情绪面评分
        """
        scores = []
        
        try:
            # 1. 涨跌幅评分
            change_pct = stock_info.get('change_pct', 0)
            if 0 <= change_pct <= 3:
                change_score = 80
            elif 3 < change_pct <= 7:
                change_score = 70
            elif -3 <= change_pct < 0:
                change_score = 60
            elif 7 < change_pct <= 10:
                change_score = 50
            elif change_pct > 10:
                change_score = 40  # 涨幅过大
            else:
                change_score = 30
            scores.append(change_score)
            
            # 2. 成交量评分 (放量上涨较好)
            volume = stock_info.get('volume', 0)
            amount = stock_info.get('amount', 0)
            
            if volume > 0 and amount > 0:
                # 简单的成交量评分逻辑
                avg_price = amount / volume
                if avg_price > 0:
                    volume_score = 70  # 基础分
                    scores.append(volume_score)
            
            # 3. 相对强弱评分 (相对大盘)
            if market_data is not None and not market_data.empty:
                # 这里可以添加相对大盘的强弱评分
                pass
            
            if scores:
                return np.mean(scores)
            return 50.0
            
        except Exception as e:
            logger.warning(f"情绪面评分计算失败: {e}")
            return 50.0


class StockScreening:
    """股票筛选主类"""
    
    def __init__(self, 
                 weight_technical: float = 0.4,
                 weight_fundamental: float = 0.3,
                 weight_sentiment: float = 0.2,
                 weight_momentum: float = 0.1):
        """
        初始化筛选器
        
        Args:
            weight_technical: 技术面权重
            weight_fundamental: 基本面权重
            weight_sentiment: 情绪面权重
            weight_momentum: 动量权重
        """
        self.weight_technical = weight_technical
        self.weight_fundamental = weight_fundamental
        self.weight_sentiment = weight_sentiment
        self.weight_momentum = weight_momentum
        
        self.technical_scorer = TechnicalScorer()
        self.fundamental_scorer = FundamentalScorer()
        self.sentiment_scorer = SentimentScorer()
        
        logger.info(f"股票筛选器初始化完成, 权重配置: 技术={weight_technical}, 基本面={weight_fundamental}, "
                   f"情绪={weight_sentiment}, 动量={weight_momentum}")
    
    def screen_stocks_by_criteria(self, stock_list: pd.DataFrame,
                                  min_market_cap: float = 10,
                                  max_pe: float = 100,
                                  min_pe: float = 0,
                                  exclude_st: bool = True) -> pd.DataFrame:
        """
        按条件筛选股票
        
        Args:
            stock_list: 股票列表
            min_market_cap: 最小市值(亿元)
            max_pe: 最大市盈率
            min_pe: 最小市盈率
            exclude_st: 是否排除ST股票
            
        Returns:
            筛选后的股票列表
        """
        logger.info("开始按条件筛选股票...")
        
        filtered = stock_list.copy()
        
        # 市值筛选
        if 'total_mv' in filtered.columns:
            filtered = filtered[filtered['total_mv'] >= min_market_cap]
            logger.info(f"市值筛选后: {len(filtered)}只")
        
        # 市盈率筛选
        if 'pe' in filtered.columns:
            filtered = filtered[(filtered['pe'] > min_pe) & (filtered['pe'] < max_pe)]
            logger.info(f"市盈率筛选后: {len(filtered)}只")
        
        # 排除ST股票
        if exclude_st and 'name' in filtered.columns:
            filtered = filtered[~filtered['name'].str.contains('ST|退', na=False)]
            logger.info(f"排除ST后: {len(filtered)}只")
        
        # 排除停牌股票
        if 'price' in filtered.columns:
            filtered = filtered[filtered['price'] > 0]
            logger.info(f"排除停牌后: {len(filtered)}只")
        
        logger.info(f"条件筛选完成, 共{len(filtered)}只股票")
        return filtered
    
    def calculate_stock_score(self, ts_code: str, 
                            stock_info: Dict,
                            daily_data: pd.DataFrame = None,
                            financial_data: pd.DataFrame = None) -> StockScore:
        """
        计算单个股票的综合评分
        
        Args:
            ts_code: 股票代码
            stock_info: 股票信息
            daily_data: 日线数据
            financial_data: 财务数据
            
        Returns:
            股票评分对象
        """
        # 计算各维度评分
        technical_score = self.technical_scorer.calculate_technical_score(daily_data)
        fundamental_score = self.fundamental_scorer.calculate_fundamental_score(stock_info, financial_data)
        sentiment_score = self.sentiment_scorer.calculate_sentiment_score(stock_info)
        momentum_score = self.technical_scorer.calculate_momentum_score(daily_data)
        
        # 加权总分
        total_score = (
            self.weight_technical * technical_score +
            self.weight_fundamental * fundamental_score +
            self.weight_sentiment * sentiment_score +
            self.weight_momentum * momentum_score
        )
        
        # 创建评分对象
        score = StockScore(
            ts_code=ts_code,
            name=stock_info.get('name', ''),
            industry=stock_info.get('industry', '未分类'),
            technical_score=round(technical_score, 2),
            fundamental_score=round(fundamental_score, 2),
            sentiment_score=round(sentiment_score, 2),
            momentum_score=round(momentum_score, 2),
            total_score=round(total_score, 2),
            price=stock_info.get('price', 0),
            change_pct=stock_info.get('change_pct', 0),
            volume=stock_info.get('volume', 0),
            market_cap=stock_info.get('total_mv', 0),
            pe=stock_info.get('pe', 0),
            pb=stock_info.get('pb', 0)
        )
        
        return score
    
    def rank_stocks_by_industry(self, stock_list: pd.DataFrame,
                               daily_data_dict: Dict[str, pd.DataFrame],
                               financial_data_dict: Dict[str, pd.DataFrame],
                               top_per_industry: int = 10) -> Dict[str, List[StockScore]]:
        """
        按行业排名股票
        
        Args:
            stock_list: 股票列表
            daily_data_dict: 日线数据字典
            financial_data_dict: 财务数据字典
            top_per_industry: 每个行业取前N名
            
        Returns:
            按行业分组的排名结果
        """
        logger.info(f"开始按行业排名股票, 每个行业取前{top_per_industry}名...")
        
        # 按行业分组
        industry_groups = defaultdict(list)
        
        for _, stock in stock_list.iterrows():
            ts_code = stock['ts_code']
            stock_info = stock.to_dict()
            
            # 计算评分
            score = self.calculate_stock_score(
                ts_code=ts_code,
                stock_info=stock_info,
                daily_data=daily_data_dict.get(ts_code),
                financial_data=financial_data_dict.get(ts_code)
            )
            
            industry_groups[score.industry].append(score)
        
        # 每个行业内部按总分排序, 取前N名
        results = {}
        for industry, scores in industry_groups.items():
            # 按总分降序排序
            sorted_scores = sorted(scores, key=lambda x: x.total_score, reverse=True)
            # 取前N名
            results[industry] = sorted_scores[:top_per_industry]
            logger.info(f"{industry}: 前{min(len(sorted_scores), top_per_industry)}名")
        
        return results
    
    def get_top_overall(self, industry_rankings: Dict[str, List[StockScore]], 
                       top_n: int = 50) -> List[StockScore]:
        """
        获取全市场排名前N的股票
        
        Args:
            industry_rankings: 按行业排名的结果
            top_n: 前N名
            
        Returns:
            排名前N的股票列表
        """
        logger.info(f"获取全市场排名前{top_n}的股票...")
        
        # 合并所有股票
        all_scores = []
        for industry, scores in industry_rankings.items():
            all_scores.extend(scores)
        
        # 按总分排序
        sorted_scores = sorted(all_scores, key=lambda x: x.total_score, reverse=True)
        
        # 取前N名
        top_scores = sorted_scores[:top_n]
        
        logger.info(f"完成排名, 前{top_n}名:")
        for i, score in enumerate(top_scores[:10], 1):
            logger.info(f"  {i}. {score.name}({score.ts_code}) - {score.industry} - 得分: {score.total_score}")
        
        return top_scores
    
    def convert_scores_to_dataframe(self, scores: List[StockScore]) -> pd.DataFrame:
        """
        将评分列表转换为DataFrame
        
        Args:
            scores: 评分列表
            
        Returns:
            DataFrame
        """
        data = [score.to_dict() for score in scores]
        df = pd.DataFrame(data)
        df['rank'] = range(1, len(df) + 1)
        return df


class IndustryAnalyzer:
    """行业分析器"""
    
    @staticmethod
    def analyze_industry_performance(stock_list: pd.DataFrame) -> pd.DataFrame:
        """
        分析行业表现
        
        Args:
            stock_list: 股票列表
            
        Returns:
            行业分析结果
        """
        if 'industry' not in stock_list.columns:
            return pd.DataFrame()
        
        # 按行业分组统计
        industry_stats = stock_list.groupby('industry').agg({
            'change_pct': ['mean', 'count', 'std'],
            'volume': 'sum',
            'amount': 'sum',
            'total_mv': 'sum'
        }).round(2)
        
        industry_stats.columns = ['avg_change', 'stock_count', 'std_change', 'total_volume', 'total_amount', 'total_market_cap']
        industry_stats = industry_stats.sort_values('avg_change', ascending=False)
        
        return industry_stats
    
    @staticmethod
    def get_best_industries(industry_stats: pd.DataFrame, top_n: int = 5) -> List[str]:
        """
        获取表现最好的行业
        
        Args:
            industry_stats: 行业统计数据
            top_n: 前N名
            
        Returns:
            行业列表
        """
        if industry_stats.empty:
            return []
        
        return industry_stats.head(top_n).index.tolist()
