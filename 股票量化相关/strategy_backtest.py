"""
股票量化交易软件 - 策略构建与回测模块
支持自定义交易策略、多策略回测、绩效评估
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Callable, Any
from abc import ABC, abstractmethod
from dataclasses import dataclass
import logging
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from .data_fetcher import DataFetcher
from .config import BACKTEST_CONFIG, RESULTS_DIR

logger = logging.getLogger(__name__)

# 设置中文显示
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False


@dataclass
class Trade:
    """交易记录"""
    date: datetime
    action: str  # 'buy' or 'sell'
    price: float
    shares: int
    amount: float
    capital: float


@dataclass
class BacktestResult:
    """回测结果"""
    strategy_name: str
    initial_capital: float
    final_capital: float
    total_return: float
    annual_return: float
    max_drawdown: float
    sharpe_ratio: float
    win_rate: float
    total_trades: int
    avg_trade_return: float
    trades: pd.DataFrame
    equity_curve: pd.DataFrame
    benchmark_return: float
    excess_return: float


class BaseStrategy(ABC):
    """策略基类"""
    
    def __init__(self, name: str):
        self.name = name
        self.parameters = {}
    
    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        生成交易信号
        
        Args:
            data: 股票数据
            
        Returns:
            添加了signal列的DataFrame
        """
        pass
    
    @abstractmethod
    def calculate_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        计算技术指标
        
        Args:
            data: 股票数据
            
        Returns:
            添加了指标列的DataFrame
        """
        pass
    
    def set_parameters(self, **kwargs):
        """设置策略参数"""
        self.parameters.update(kwargs)


class MAStrategy(BaseStrategy):
    """双均线策略"""
    
    def __init__(self, fast_period: int = 5, slow_period: int = 20):
        super().__init__('双均线策略')
        self.fast_period = fast_period
        self.slow_period = slow_period
        self.set_parameters(fast_period=fast_period, slow_period=slow_period)
    
    def calculate_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """计算移动平均线"""
        df = data.copy()
        df['ma_fast'] = df['close'].rolling(self.fast_period).mean()
        df['ma_slow'] = df['close'].rolling(self.slow_period).mean()
        return df
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """生成双均线交叉信号"""
        df = self.calculate_indicators(data)
        
        df['signal'] = 0
        
        # 金叉买入
        df.loc[(df['ma_fast'] > df['ma_slow']) & 
               (df['ma_fast'].shift(1) <= df['ma_slow'].shift(1)), 'signal'] = 1
        
        # 死叉卖出
        df.loc[(df['ma_fast'] < df['ma_slow']) & 
               (df['ma_fast'].shift(1) >= df['ma_slow'].shift(1)), 'signal'] = -1
        
        return df


class RSIStrategy(BaseStrategy):
    """RSI策略"""
    
    def __init__(self, overbought: int = 70, oversold: int = 30, period: int = 14):
        super().__init__('RSI策略')
        self.overbought = overbought
        self.oversold = oversold
        self.period = period
        self.set_parameters(overbought=overbought, oversold=oversold, period=period)
    
    def calculate_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """计算RSI指标"""
        df = data.copy()
        
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(self.period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(self.period).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        return df
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """生成RSI交易信号"""
        df = self.calculate_indicators(data)
        
        df['signal'] = 0
        
        # 超卖买入
        df.loc[(df['rsi'] < self.oversold) & 
               (df['rsi'].shift(1) >= self.oversold), 'signal'] = 1
        
        # 超买卖出
        df.loc[(df['rsi'] > self.overbought) & 
               (df['rsi'].shift(1) <= self.overbought), 'signal'] = -1
        
        return df


class MACDStrategy(BaseStrategy):
    """MACD策略"""
    
    def __init__(self, fast: int = 12, slow: int = 26, signal: int = 9):
        super().__init__('MACD策略')
        self.fast = fast
        self.slow = slow
        self.signal_period = signal
        self.set_parameters(fast=fast, slow=slow, signal=signal)
    
    def calculate_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """计算MACD指标"""
        df = data.copy()
        
        ema_fast = df['close'].ewm(span=self.fast).mean()
        ema_slow = df['close'].ewm(span=self.slow).mean()
        df['macd'] = ema_fast - ema_slow
        df['macd_signal'] = df['macd'].ewm(span=self.signal_period).mean()
        df['macd_histogram'] = df['macd'] - df['macd_signal']
        
        return df
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """生成MACD交易信号"""
        df = self.calculate_indicators(data)
        
        df['signal'] = 0
        
        # MACD上穿信号线买入
        df.loc[(df['macd'] > df['macd_signal']) & 
               (df['macd'].shift(1) <= df['macd_signal'].shift(1)), 'signal'] = 1
        
        # MACD下穿信号线卖出
        df.loc[(df['macd'] < df['macd_signal']) & 
               (df['macd'].shift(1) >= df['macd_signal'].shift(1)), 'signal'] = -1
        
        return df


class BollingerBandsStrategy(BaseStrategy):
    """布林带策略"""
    
    def __init__(self, period: int = 20, std_dev: float = 2.0):
        super().__init__('布林带策略')
        self.period = period
        self.std_dev = std_dev
        self.set_parameters(period=period, std_dev=std_dev)
    
    def calculate_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """计算布林带指标"""
        df = data.copy()
        
        df['bb_middle'] = df['close'].rolling(self.period).mean()
        bb_std = df['close'].rolling(self.period).std()
        df['bb_upper'] = df['bb_middle'] + self.std_dev * bb_std
        df['bb_lower'] = df['bb_middle'] - self.std_dev * bb_std
        
        return df
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """生成布林带交易信号"""
        df = self.calculate_indicators(data)
        
        df['signal'] = 0
        
        # 价格触及下轨买入
        df.loc[(df['close'] <= df['bb_lower']) & 
               (df['close'].shift(1) > df['bb_lower'].shift(1)), 'signal'] = 1
        
        # 价格触及上轨卖出
        df.loc[(df['close'] >= df['bb_upper']) & 
               (df['close'].shift(1) < df['bb_upper'].shift(1)), 'signal'] = -1
        
        return df


class MultiIndicatorStrategy(BaseStrategy):
    """多指标组合策略"""
    
    def __init__(self, 
                 ma_fast: int = 5, 
                 ma_slow: int = 20,
                 rsi_overbought: int = 70,
                 rsi_oversold: int = 30):
        super().__init__('多指标组合策略')
        self.ma_fast = ma_fast
        self.ma_slow = ma_slow
        self.rsi_overbought = rsi_overbought
        self.rsi_oversold = rsi_oversold
        self.set_parameters(
            ma_fast=ma_fast, 
            ma_slow=ma_slow,
            rsi_overbought=rsi_overbought,
            rsi_oversold=rsi_oversold
        )
    
    def calculate_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """计算多个技术指标"""
        df = data.copy()
        
        # 移动平均线
        df['ma_fast'] = df['close'].rolling(self.ma_fast).mean()
        df['ma_slow'] = df['close'].rolling(self.ma_slow).mean()
        
        # RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # MACD
        ema_fast = df['close'].ewm(span=12).mean()
        ema_slow = df['close'].ewm(span=26).mean()
        df['macd'] = ema_fast - ema_slow
        df['macd_signal'] = df['macd'].ewm(span=9).mean()
        
        return df
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """生成组合交易信号"""
        df = self.calculate_indicators(data)
        
        df['signal'] = 0
        
        # 买入条件: MA金叉 且 RSI不超买
        buy_condition = (
            (df['ma_fast'] > df['ma_slow']) & 
            (df['ma_fast'].shift(1) <= df['ma_slow'].shift(1)) &
            (df['rsi'] < self.rsi_overbought) &
            (df['macd'] > df['macd_signal'])
        )
        
        # 卖出条件: MA死叉 或 RSI超买
        sell_condition = (
            ((df['ma_fast'] < df['ma_slow']) & 
             (df['ma_fast'].shift(1) >= df['ma_slow'].shift(1))) |
            (df['rsi'] > self.rsi_overbought)
        )
        
        df.loc[buy_condition, 'signal'] = 1
        df.loc[sell_condition, 'signal'] = -1
        
        return df


class BacktestEngine:
    """回测引擎"""
    
    def __init__(self, 
                 initial_capital: float = BACKTEST_CONFIG['initial_capital'],
                 commission_rate: float = BACKTEST_CONFIG['commission_rate'],
                 slippage: float = BACKTEST_CONFIG['slippage']):
        """
        初始化回测引擎
        
        Args:
            initial_capital: 初始资金
            commission_rate: 手续费率
            slippage: 滑点
        """
        self.initial_capital = initial_capital
        self.commission_rate = commission_rate
        self.slippage = slippage
        
    def run_backtest(self, 
                     strategy: BaseStrategy,
                     data: pd.DataFrame,
                     position_size: float = BACKTEST_CONFIG['position_size']) -> BacktestResult:
        """
        运行回测
        
        Args:
            strategy: 交易策略
            data: 股票数据
            position_size: 单只股票最大仓位
            
        Returns:
            回测结果
        """
        logger.info(f"开始回测策略: {strategy.name}")
        
        df = strategy.generate_signals(data.copy())
        
        capital = self.initial_capital
        position = 0  # 持仓数量
        trades = []  # 交易记录
        equity_values = []  # 资产曲线
        
        for idx, row in df.iterrows():
            price = row['close']
            signal = row['signal']
            
            # 考虑滑点的价格
            actual_price = price * (1 + self.slippage if signal == 1 else 1 - self.slippage if signal == -1 else 1)
            
            if signal == 1 and position == 0:  # 买入信号
                max_amount = capital * position_size
                shares = int(max_amount / actual_price)
                
                if shares > 0:
                    amount = shares * actual_price
                    commission = amount * self.commission_rate
                    capital = capital - amount - commission
                    position = shares
                    
                    trades.append(Trade(
                        date=idx,
                        action='buy',
                        price=actual_price,
                        shares=shares,
                        amount=amount,
                        capital=capital
                    ))
            
            elif signal == -1 and position > 0:  # 卖出信号
                amount = position * actual_price
                commission = amount * self.commission_rate
                capital = capital + amount - commission
                
                trades.append(Trade(
                    date=idx,
                    action='sell',
                    price=actual_price,
                    shares=position,
                    amount=amount,
                    capital=capital
                ))
                
                position = 0
            
            # 记录资产价值
            equity = capital + position * price
            equity_values.append(equity)
        
        df['equity'] = equity_values
        
        # 计算绩效指标
        result = self._calculate_performance(df, trades, strategy.name)
        
        logger.info(f"回测完成: 总收益率 {result.total_return:.2f}%")
        
        return result
    
    def _calculate_performance(self, 
                              data: pd.DataFrame, 
                              trades: List[Trade],
                              strategy_name: str) -> BacktestResult:
        """
        计算绩效指标
        
        Args:
            data: 包含资产曲线的数据
            trades: 交易记录
            strategy_name: 策略名称
            
        Returns:
            回测结果
        """
        equity_curve = data['equity']
        
        # 收益率
        total_return = (equity_curve.iloc[-1] / self.initial_capital - 1) * 100
        
        # 年化收益率
        days = len(data)
        annual_return = (equity_curve.iloc[-1] / self.initial_capital) ** (252 / days) - 1
        annual_return *= 100
        
        # 最大回撤
        cumulative = (equity_curve / self.initial_capital)
        rolling_max = cumulative.expanding().max()
        drawdown = (cumulative - rolling_max) / rolling_max
        max_drawdown = drawdown.min() * 100
        
        # 夏普比率
        returns = equity_curve.pct_change().dropna()
        sharpe_ratio = returns.mean() / returns.std() * np.sqrt(252) if returns.std() > 0 else 0
        
        # 胜率
        sell_trades = [t for t in trades if t.action == 'sell']
        if len(sell_trades) > 0:
            # 计算每笔交易的收益率
            buy_trades = {t.date: t for t in trades if t.action == 'buy'}
            winning_trades = 0
            total_return_per_trade = 0
            
            for sell in sell_trades:
                # 找到对应的买入
                buy_dates = [d for d in buy_trades.keys() if d < sell.date]
                if buy_dates:
                    buy_date = max(buy_dates)
                    buy = buy_trades[buy_date]
                    trade_return = (sell.price - buy.price) / buy.price * 100
                    total_return_per_trade += trade_return
                    if trade_return > 0:
                        winning_trades += 1
            
            win_rate = winning_trades / len(sell_trades) * 100
            avg_trade_return = total_return_per_trade / len(sell_trades) if len(sell_trades) > 0 else 0
        else:
            win_rate = 0
            avg_trade_return = 0
        
        # 基准收益(买入持有)
        benchmark_return = (data['close'].iloc[-1] / data['close'].iloc[0] - 1) * 100
        excess_return = total_return - benchmark_return
        
        return BacktestResult(
            strategy_name=strategy_name,
            initial_capital=self.initial_capital,
            final_capital=equity_curve.iloc[-1],
            total_return=total_return,
            annual_return=annual_return,
            max_drawdown=max_drawdown,
            sharpe_ratio=sharpe_ratio,
            win_rate=win_rate,
            total_trades=len(trades),
            avg_trade_return=avg_trade_return,
            trades=pd.DataFrame([t.__dict__ for t in trades]),
            equity_curve=data[['equity']],
            benchmark_return=benchmark_return,
            excess_return=excess_return
        )


class StrategyComparer:
    """策略比较器"""
    
    @staticmethod
    def compare_strategies(results: List[BacktestResult]) -> pd.DataFrame:
        """
        比较多个策略
        
        Args:
            results: 回测结果列表
            
        Returns:
            比较结果DataFrame
        """
        comparison = []
        
        for result in results:
            comparison.append({
                '策略名称': result.strategy_name,
                '总收益率(%)': result.total_return,
                '年化收益率(%)': result.annual_return,
                '最大回撤(%)': result.max_drawdown,
                '夏普比率': result.sharpe_ratio,
                '胜率(%)': result.win_rate,
                '交易次数': result.total_trades,
                '超额收益(%)': result.excess_return
            })
        
        df = pd.DataFrame(comparison)
        return df.sort_values('总收益率(%)', ascending=False)
    
    @staticmethod
    def plot_comparison(results: List[BacktestResult], save_path: Optional[str] = None):
        """
        绘制策略比较图表
        
        Args:
            results: 回测结果列表
            save_path: 保存路径
        """
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # 1. 收益率对比
        ax1 = axes[0, 0]
        strategies = [r.strategy_name for r in results]
        returns = [r.total_return for r in results]
        colors = ['green' if r > 0 else 'red' for r in returns]
        
        bars = ax1.bar(strategies, returns, color=colors, alpha=0.7)
        ax1.set_ylabel('总收益率 (%)')
        ax1.set_title('策略收益率对比')
        ax1.axhline(y=0, color='black', linestyle='--', alpha=0.5)
        ax1.grid(True, alpha=0.3)
        
        # 添加数值标签
        for bar, ret in zip(bars, returns):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height(),
                    f'{ret:.2f}%', ha='center', va='bottom' if ret > 0 else 'top')
        
        # 2. 风险指标对比
        ax2 = axes[0, 1]
        x = np.arange(len(strategies))
        width = 0.35
        
        drawdowns = [abs(r.max_drawdown) for r in results]
        sharpe_ratios = [r.sharpe_ratio for r in results]
        
        ax2.bar(x - width/2, drawdowns, width, label='最大回撤(%)', color='red', alpha=0.7)
        ax2.bar(x + width/2, sharpe_ratios, width, label='夏普比率', color='blue', alpha=0.7)
        
        ax2.set_ylabel('数值')
        ax2.set_title('风险指标对比')
        ax2.set_xticks(x)
        ax2.set_xticklabels(strategies)
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 3. 资产曲线对比
        ax3 = axes[1, 0]
        for result in results:
            equity = result.equity_curve / result.initial_capital * 100
            ax3.plot(equity.index, equity, label=result.strategy_name, linewidth=2)
        
        ax3.set_ylabel('资产价值 (%)')
        ax3.set_xlabel('日期')
        ax3.set_title('资产曲线对比')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        # 4. 综合评分雷达图
        ax4 = axes[1, 1]
        categories = ['收益率', '夏普比率', '胜率', '超额收益']
        N = len(categories)
        
        angles = [n / float(N) * 2 * np.pi for n in range(N)]
        angles += angles[:1]
        
        for result in results:
            # 归一化指标
            values = [
                min(100, max(0, result.total_return)),  # 收益率
                min(100, max(0, result.sharpe_ratio * 20)),  # 夏普比率
                result.win_rate,  # 胜率
                min(100, max(0, result.excess_return))  # 超额收益
            ]
            values += values[:1]
            
            ax4.plot(angles, values, 'o-', linewidth=2, label=result.strategy_name)
            ax4.fill(angles, values, alpha=0.15)
        
        ax4.set_xticks(angles[:-1])
        ax4.set_xticklabels(categories)
        ax4.set_ylim(0, 100)
        ax4.set_title('策略综合评分')
        ax4.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
        ax4.grid(True)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            logger.info(f"策略比较图表已保存: {save_path}")
        
        plt.show()


class BacktestReport:
    """回测报告生成器"""
    
    @staticmethod
    def generate_report(result: BacktestResult) -> str:
        """
        生成回测报告
        
        Args:
            result: 回测结果
            
        Returns:
            报告文本
        """
        report = f"""
{'='*70}
{' '*15}{result.strategy_name} 回测报告
{'='*70}

【基本信息】
初始资金: ¥{result.initial_capital:,.2f}
最终资金: ¥{result.final_capital:,.2f}
回测期间: {result.equity_curve.index[0].strftime('%Y-%m-%d')} 至 {result.equity_curve.index[-1].strftime('%Y-%m-%d')}

【收益指标】
总收益率: {result.total_return:.2f}%
年化收益率: {result.annual_return:.2f}%
基准收益率: {result.benchmark_return:.2f}%
超额收益: {result.excess_return:.2f}%

【风险指标】
最大回撤: {result.max_drawdown:.2f}%
夏普比率: {result.sharpe_ratio:.2f}

【交易统计】
总交易次数: {result.total_trades}
胜率: {result.win_rate:.2f}%
平均单笔收益: {result.avg_trade_return:.2f}%

【交易记录】
{result.trades.to_string(index=False) if not result.trades.empty else '无交易记录'}

{'='*70}
"""
        return report
    
    @staticmethod
    def save_report(result: BacktestResult, save_dir: str = RESULTS_DIR):
        """
        保存回测报告
        
        Args:
            result: 回测结果
            save_dir: 保存目录
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # 保存文本报告
        report_text = BacktestReport.generate_report(result)
        report_file = f"{save_dir}/backtest_{result.strategy_name}_{timestamp}.txt"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        logger.info(f"回测报告已保存: {report_file}")
        
        # 保存CSV
        csv_file = f"{save_dir}/backtest_{result.strategy_name}_{timestamp}.csv"
        result.trades.to_csv(csv_file, index=False, encoding='utf-8-sig')
        result.equity_curve.to_csv(csv_file.replace('.csv', '_equity.csv'), encoding='utf-8-sig')
        
        logger.info(f"回测数据已保存: {csv_file}")
