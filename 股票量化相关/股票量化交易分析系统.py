"""
股票量化分析系统
功能：数据获取、技术指标计算、回测框架、可视化
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
from typing import Tuple, Dict, List, Optional
import warnings
warnings.filterwarnings('ignore')

# 设置中文显示
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号


class StockDataFetcher:
    """股票数据获取类"""
    
    @staticmethod
    def generate_sample_data(symbol: str = '600519.SH', 
                             start_date: str = '2023-01-01', 
                             end_date: str = '2024-12-31') -> pd.DataFrame:
        """
        生成模拟股票数据（实际应用中可替换为真实API）
        
        Args:
            symbol: 股票代码
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            包含OHLCV数据的DataFrame
        """
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        dates = dates[dates.weekday < 5]  # 过滤周末
        
        # 模拟股价走势（随机游走）
        np.random.seed(42)
        n = len(dates)
        
        base_price = 1500.0  # 基准价格
        returns = np.random.normal(0.001, 0.02, n)
        prices = base_price * (1 + returns).cumprod()
        
        # 生成OHLCV数据
        data = pd.DataFrame({
            'date': dates,
            'open': prices * (1 + np.random.normal(0, 0.005, n)),
            'high': prices * (1 + np.abs(np.random.normal(0, 0.01, n))),
            'low': prices * (1 - np.abs(np.random.normal(0, 0.01, n))),
            'close': prices,
            'volume': np.random.randint(1000000, 10000000, n)
        })
        
        # 确保high >= open,close >= low
        data['high'] = data[['open', 'close', 'high']].max(axis=1)
        data['low'] = data[['open', 'close', 'low']].min(axis=1)
        
        data.set_index('date', inplace=True)
        return data
    
    @staticmethod
    def read_from_csv(file_path: str) -> pd.DataFrame:
        """
        从CSV文件读取股票数据
        
        Args:
            file_path: CSV文件路径
            
        Returns:
            DataFrame
        """
        df = pd.read_csv(file_path)
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
            df.set_index('date', inplace=True)
        return df


class TechnicalIndicators:
    """技术指标计算类"""
    
    @staticmethod
    def sma(data: pd.Series, period: int) -> pd.Series:
        """
        简单移动平均线
        
        Args:
            data: 价格序列
            period: 周期
            
        Returns:
            SMA序列
        """
        return data.rolling(window=period).mean()
    
    @staticmethod
    def ema(data: pd.Series, period: int) -> pd.Series:
        """
        指数移动平均线
        
        Args:
            data: 价格序列
            period: 周期
            
        Returns:
            EMA序列
        """
        return data.ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def rsi(data: pd.Series, period: int = 14) -> pd.Series:
        """
        相对强弱指数(RSI)
        
        Args:
            data: 价格序列
            period: 周期，默认14
            
        Returns:
            RSI序列
        """
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def macd(data: pd.Series, 
             fast_period: int = 12, 
             slow_period: int = 26, 
             signal_period: int = 9) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        MACD指标
        
        Args:
            data: 价格序列
            fast_period: 快线周期
            slow_period: 慢线周期
            signal_period: 信号线周期
            
        Returns:
            (MACD线, 信号线, 柱状图)
        """
        ema_fast = TechnicalIndicators.ema(data, fast_period)
        ema_slow = TechnicalIndicators.ema(data, slow_period)
        macd_line = ema_fast - ema_slow
        signal_line = TechnicalIndicators.ema(macd_line, signal_period)
        histogram = macd_line - signal_line
        
        return macd_line, signal_line, histogram
    
    @staticmethod
    def bollinger_bands(data: pd.Series, 
                        period: int = 20, 
                        std_dev: float = 2.0) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        布林带
        
        Args:
            data: 价格序列
            period: 周期
            std_dev: 标准差倍数
            
        Returns:
            (上轨, 中轨, 下轨)
        """
        middle = TechnicalIndicators.sma(data, period)
        upper = middle + (data.rolling(window=period).std() * std_dev)
        lower = middle - (data.rolling(window=period).std() * std_dev)
        
        return upper, middle, lower
    
    @staticmethod
    def calculate_all_indicators(data: pd.DataFrame) -> pd.DataFrame:
        """
        计算所有技术指标
        
        Args:
            data: 原始OHLCV数据
            
        Returns:
            包含所有指标的DataFrame
        """
        df = data.copy()
        
        # 移动平均线
        df['SMA_5'] = TechnicalIndicators.sma(df['close'], 5)
        df['SMA_10'] = TechnicalIndicators.sma(df['close'], 10)
        df['SMA_20'] = TechnicalIndicators.sma(df['close'], 20)
        df['EMA_12'] = TechnicalIndicators.ema(df['close'], 12)
        df['EMA_26'] = TechnicalIndicators.ema(df['close'], 26)
        
        # RSI
        df['RSI'] = TechnicalIndicators.rsi(df['close'], 14)
        
        # MACD
        macd, signal, histogram = TechnicalIndicators.macd(df['close'])
        df['MACD'] = macd
        df['MACD_Signal'] = signal
        df['MACD_Histogram'] = histogram
        
        # 布林带
        upper, middle, lower = TechnicalIndicators.bollinger_bands(df['close'])
        df['BB_Upper'] = upper
        df['BB_Middle'] = middle
        df['BB_Lower'] = lower
        
        return df


class TradingStrategy:
    """交易策略基类"""
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        生成交易信号
        
        Args:
            data: 包含技术指标的数据
            
        Returns:
            添加了信号列的DataFrame
        """
        raise NotImplementedError("子类必须实现generate_signals方法")


class MAStrategy(TradingStrategy):
    """双均线策略"""
    
    def __init__(self, fast_period: int = 5, slow_period: int = 20):
        self.fast_period = fast_period
        self.slow_period = slow_period
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        双均线交叉策略
        - 快线上穿慢线：买入信号
        - 快线下穿慢线：卖出信号
        """
        df = data.copy()
        
        fast_ma = f'SMA_{self.fast_period}'
        slow_ma = f'SMA_{self.slow_period}'
        
        df['signal'] = 0
        
        # 金叉：买入
        df.loc[(df[fast_ma] > df[slow_ma]) & 
               (df[fast_ma].shift(1) <= df[slow_ma].shift(1)), 'signal'] = 1
        
        # 死叉：卖出
        df.loc[(df[fast_ma] < df[slow_ma]) & 
               (df[fast_ma].shift(1) >= df[slow_ma].shift(1)), 'signal'] = -1
        
        return df


class RSIStrategy(TradingStrategy):
    """RSI策略"""
    
    def __init__(self, overbought: int = 70, oversold: int = 30, period: int = 14):
        self.overbought = overbought
        self.oversold = oversold
        self.period = period
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        RSI策略
        - RSI < 30：超卖，买入
        - RSI > 70：超买，卖出
        """
        df = data.copy()
        
        df['signal'] = 0
        
        # 超卖买入
        df.loc[(df['RSI'] < self.oversold) & 
               (df['RSI'].shift(1) >= self.oversold), 'signal'] = 1
        
        # 超买卖出
        df.loc[(df['RSI'] > self.overbought) & 
               (df['RSI'].shift(1) <= self.overbought), 'signal'] = -1
        
        return df


class BacktestEngine:
    """回测引擎"""
    
    def __init__(self, initial_capital: float = 100000.0):
        self.initial_capital = initial_capital
    
    def run_backtest(self, data: pd.DataFrame) -> Dict:
        """
        运行回测
        
        Args:
            data: 包含交易信号的数据
            
        Returns:
            回测结果字典
        """
        df = data.copy()
        
        # 初始化
        capital = self.initial_capital
        position = 0  # 持仓数量
        trades = []  # 交易记录
        portfolio_value = []
        
        for idx, row in df.iterrows():
            price = row['close']
            signal = row['signal']
            
            if signal == 1 and position == 0:  # 买入
                shares = (capital * 0.95) // price  # 95%仓位
                if shares > 0:
                    position = shares
                    capital = capital - shares * price
                    trades.append({
                        'date': idx,
                        'action': 'buy',
                        'price': price,
                        'shares': shares,
                        'capital': capital
                    })
            
            elif signal == -1 and position > 0:  # 卖出
                capital = capital + position * price
                trades.append({
                    'date': idx,
                    'action': 'sell',
                    'price': price,
                    'shares': position,
                    'capital': capital
                })
                position = 0
            
            # 计算当前资产价值
            portfolio_value.append(capital + position * price)
        
        df['portfolio_value'] = portfolio_value
        
        # 计算收益指标
        returns = df['portfolio_value'].pct_change().dropna()
        buy_and_hold_return = (df['close'].iloc[-1] / df['close'].iloc[0] - 1) * 100
        strategy_return = (df['portfolio_value'].iloc[-1] / self.initial_capital - 1) * 100
        
        # 计算最大回撤
        cumulative = (1 + returns).cumprod()
        rolling_max = cumulative.expanding().max()
        drawdown = (cumulative - rolling_max) / rolling_max
        max_drawdown = drawdown.min() * 100
        
        # 计算夏普比率
        sharpe_ratio = returns.mean() / returns.std() * np.sqrt(252) if returns.std() > 0 else 0
        
        # 计算胜率
        winning_trades = [t for t in trades if t['action'] == 'sell' and 
                         t['capital'] > self.initial_capital]
        win_rate = len(winning_trades) / len([t for t in trades if t['action'] == 'sell']) * 100 \
                   if len([t for t in trades if t['action'] == 'sell']) > 0 else 0
        
        return {
            'data': df,
            'trades': pd.DataFrame(trades),
            'initial_capital': self.initial_capital,
            'final_capital': df['portfolio_value'].iloc[-1],
            'strategy_return': strategy_return,
            'buy_and_hold_return': buy_and_hold_return,
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe_ratio,
            'win_rate': win_rate,
            'total_trades': len(trades)
        }


class PerformanceVisualizer:
    """绩效可视化类"""
    
    @staticmethod
    def plot_price_and_indicators(data: pd.DataFrame, 
                                  title: str = "股价与技术指标"):
        """
        绘制股价和技术指标图表
        
        Args:
            data: 包含价格和指标的数据
            title: 图表标题
        """
        fig, axes = plt.subplots(4, 1, figsize=(14, 12))
        
        # 1. 价格和移动平均线
        ax1 = axes[0]
        ax1.plot(data.index, data['close'], label='收盘价', linewidth=1)
        ax1.plot(data.index, data['SMA_5'], label='SMA5', alpha=0.7)
        ax1.plot(data.index, data['SMA_20'], label='SMA20', alpha=0.7)
        ax1.fill_between(data.index, data['BB_Lower'], data['BB_Upper'], 
                        alpha=0.2, label='布林带')
        ax1.set_ylabel('价格')
        ax1.set_title(title)
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. RSI
        ax2 = axes[1]
        ax2.plot(data.index, data['RSI'], label='RSI', color='purple')
        ax2.axhline(y=70, color='r', linestyle='--', alpha=0.5, label='超买线(70)')
        ax2.axhline(y=30, color='g', linestyle='--', alpha=0.5, label='超卖线(30)')
        ax2.set_ylabel('RSI')
        ax2.set_ylim(0, 100)
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 3. MACD
        ax3 = axes[2]
        ax3.plot(data.index, data['MACD'], label='MACD', linewidth=1)
        ax3.plot(data.index, data['MACD_Signal'], label='Signal', linewidth=1)
        ax3.bar(data.index, data['MACD_Histogram'], 
                label='Histogram', alpha=0.5, color='gray')
        ax3.set_ylabel('MACD')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        # 4. 成交量
        ax4 = axes[3]
        colors = ['red' if data['close'].iloc[i] >= data['open'].iloc[i] else 'green' 
                 for i in range(len(data))]
        ax4.bar(data.index, data['volume'], color=colors, alpha=0.6)
        ax4.set_ylabel('成交量')
        ax4.set_xlabel('日期')
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('price_and_indicators.png', dpi=150, bbox_inches='tight')
        plt.show()
    
    @staticmethod
    def plot_backtest_results(result: Dict, title: str = "回测结果"):
        """
        绘制回测结果图表
        
        Args:
            result: 回测结果字典
            title: 图表标题
        """
        df = result['data']
        trades = result['trades']
        
        fig, axes = plt.subplots(2, 1, figsize=(14, 10))
        
        # 1. 资产曲线对比
        ax1 = axes[0]
        ax1.plot(df.index, df['portfolio_value'], label='策略资产', 
                linewidth=2, color='blue')
        
        buy_hold = df['close'] / df['close'].iloc[0] * result['initial_capital']
        ax1.plot(df.index, buy_hold, label='买入持有', 
                linewidth=2, color='orange', alpha=0.7)
        
        # 标记买卖点
        buy_signals = trades[trades['action'] == 'buy']
        sell_signals = trades[trades['action'] == 'sell']
        
        ax1.scatter(buy_signals['date'], 
                   df.loc[buy_signals['date'], 'portfolio_value'],
                   marker='^', color='red', s=100, label='买入', zorder=5)
        ax1.scatter(sell_signals['date'], 
                   df.loc[sell_signals['date'], 'portfolio_value'],
                   marker='v', color='green', s=100, label='卖出', zorder=5)
        
        ax1.set_ylabel('资产价值')
        ax1.set_title(title)
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. 回撤分析
        ax2 = axes[1]
        returns = df['portfolio_value'].pct_change().dropna()
        cumulative = (1 + returns).cumprod()
        rolling_max = cumulative.expanding().max()
        drawdown = (cumulative - rolling_max) / rolling_max * 100
        
        ax2.fill_between(df.index, drawdown, 0, alpha=0.3, color='red')
        ax2.plot(df.index, drawdown, color='red', linewidth=1)
        ax2.set_ylabel('回撤 (%)')
        ax2.set_xlabel('日期')
        ax2.set_title('策略回撤')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('backtest_results.png', dpi=150, bbox_inches='tight')
        plt.show()
    
    @staticmethod
    def print_performance_report(result: Dict):
        """
        打印绩效报告
        
        Args:
            result: 回测结果字典
        """
        print("\n" + "="*60)
        print("量化策略绩效报告".center(60))
        print("="*60)
        
        print(f"\n初始资金: ¥{result['initial_capital']:,.2f}")
        print(f"最终资金: ¥{result['final_capital']:,.2f}")
        
        print(f"\n策略收益率: {result['strategy_return']:.2f}%")
        print(f"买入持有收益率: {result['buy_and_hold_return']:.2f}%")
        print(f"超额收益: {result['strategy_return'] - result['buy_and_hold_return']:.2f}%")
        
        print(f"\n最大回撤: {result['max_drawdown']:.2f}%")
        print(f"夏普比率: {result['sharpe_ratio']:.2f}")
        print(f"胜率: {result['win_rate']:.2f}%")
        print(f"总交易次数: {result['total_trades']}")
        
        print("\n" + "="*60)
        
        if not result['trades'].empty:
            print("\n交易记录:")
            print(result['trades'].to_string(index=False))


class StockQuantAnalysis:
    """股票量化分析主类"""
    
    def __init__(self, initial_capital: float = 100000.0):
        self.initial_capital = initial_capital
        self.data_fetcher = StockDataFetcher()
        self.indicators = TechnicalIndicators()
        self.backtest_engine = BacktestEngine(initial_capital)
        self.visualizer = PerformanceVisualizer()
    
    def run_analysis(self, strategy: TradingStrategy, 
                     data_source: str = 'generate',
                     file_path: Optional[str] = None) -> Dict:
        """
        运行完整的量化分析流程
        
        Args:
            strategy: 交易策略
            data_source: 数据源 ('generate' 或 'csv')
            file_path: CSV文件路径（当data_source='csv'时使用）
            
        Returns:
            回测结果
        """
        print("步骤1: 获取股票数据...")
        if data_source == 'csv' and file_path:
            data = self.data_fetcher.read_from_csv(file_path)
        else:
            data = self.data_fetcher.generate_sample_data()
        
        print(f"数据获取完成，共{len(data)}条记录\n")
        
        print("步骤2: 计算技术指标...")
        data = self.indicators.calculate_all_indicators(data)
        print("技术指标计算完成\n")
        
        print("步骤3: 生成交易信号...")
        data = strategy.generate_signals(data)
        signal_counts = data['signal'].value_counts()
        print(f"买入信号: {signal_counts.get(1, 0)}次")
        print(f"卖出信号: {signal_counts.get(-1, 0)}次\n")
        
        print("步骤4: 运行回测...")
        result = self.backtest_engine.run_backtest(data)
        print("回测完成\n")
        
        print("步骤5: 生成可视化...")
        self.visualizer.plot_price_and_indicators(data, "股价与技术指标")
        self.visualizer.plot_backtest_results(result, "策略回测结果")
        
        print("步骤6: 输出绩效报告...")
        self.visualizer.print_performance_report(result)
        
        return result


def main():
    """主函数"""
    print("股票量化分析系统")
    print("="*60)
    
    # 创建分析实例
    analyzer = StockQuantAnalysis(initial_capital=100000.0)
    
    # 测试不同策略
    
    # 1. 双均线策略
    print("\n【策略1：双均线交叉策略】")
    print("-"*60)
    ma_strategy = MAStrategy(fast_period=5, slow_period=20)
    result_ma = analyzer.run_analysis(ma_strategy, data_source='generate')
    
    # 2. RSI策略
    print("\n\n【策略2：RSI超买超卖策略】")
    print("-"*60)
    rsi_strategy = RSIStrategy(overbought=70, oversold=30, period=14)
    result_rsi = analyzer.run_analysis(rsi_strategy, data_source='generate')
    
    # 策略对比
    print("\n\n【策略对比】")
    print("-"*60)
    print(f"双均线策略收益率: {result_ma['strategy_return']:.2f}%")
    print(f"RSI策略收益率: {result_rsi['strategy_return']:.2f}%")
    
    if result_ma['strategy_return'] > result_rsi['strategy_return']:
        print("双均线策略表现更优！")
    else:
        print("RSI策略表现更优！")


if __name__ == "__main__":
    main()
