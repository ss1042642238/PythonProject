"""
股票量化分析系统 - 简化演示版
无需额外依赖，使用纯Python实现基础功能
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict, Tuple


class StockDataFetcher:
    """股票数据获取类"""
    
    @staticmethod
    def generate_sample_data(days: int = 500) -> List[Dict]:
        """生成模拟股票数据"""
        data = []
        base_price = 1500.0
        price = base_price
        
        start_date = datetime(2023, 1, 1)
        
        random.seed(42)
        
        for i in range(days):
            date = start_date + timedelta(days=i)
            
            # 跳过周末
            if date.weekday() >= 5:
                continue
            
            # 随机价格变动
            change_pct = random.uniform(-0.03, 0.03)
            open_price = price
            close_price = price * (1 + change_pct)
            high_price = max(open_price, close_price) * random.uniform(1.0, 1.02)
            low_price = min(open_price, close_price) * random.uniform(0.98, 1.0)
            volume = random.randint(1000000, 10000000)
            
            data.append({
                'date': date.strftime('%Y-%m-%d'),
                'open': round(open_price, 2),
                'high': round(high_price, 2),
                'low': round(low_price, 2),
                'close': round(close_price, 2),
                'volume': volume
            })
            
            price = close_price
        
        return data


class TechnicalIndicators:
    """技术指标计算类"""
    
    @staticmethod
    def calculate_sma(data: List[Dict], period: int = 20) -> List[float]:
        """计算简单移动平均线"""
        sma_values = []
        for i in range(len(data)):
            if i < period - 1:
                sma_values.append(None)
            else:
                prices = [data[j]['close'] for j in range(i - period + 1, i + 1)]
                sma_values.append(sum(prices) / period)
        return sma_values
    
    @staticmethod
    def calculate_rsi(data: List[Dict], period: int = 14) -> List[float]:
        """计算相对强弱指数(RSI)"""
        rsi_values = []
        
        for i in range(len(data)):
            if i < period:
                rsi_values.append(None)
                continue
            
            # 计算涨跌幅
            gains = []
            losses = []
            
            for j in range(i - period + 1, i + 1):
                change = data[j]['close'] - data[j - 1]['close']
                if change > 0:
                    gains.append(change)
                    losses.append(0)
                else:
                    gains.append(0)
                    losses.append(abs(change))
            
            avg_gain = sum(gains) / period
            avg_loss = sum(losses) / period
            
            if avg_loss == 0:
                rsi_values.append(100)
            else:
                rs = avg_gain / avg_loss
                rsi = 100 - (100 / (1 + rs))
                rsi_values.append(round(rsi, 2))
        
        return rsi_values
    
    @staticmethod
    def calculate_ema(data: List[Dict], period: int = 12) -> List[float]:
        """计算指数移动平均线"""
        ema_values = []
        multiplier = 2 / (period + 1)
        
        # 第一个EMA值使用SMA
        first_ema = sum([d['close'] for d in data[:period]]) / period
        
        for i in range(len(data)):
            if i < period - 1:
                ema_values.append(None)
            elif i == period - 1:
                ema_values.append(first_ema)
            else:
                ema = (data[i]['close'] * multiplier) + (ema_values[-1] * (1 - multiplier))
                ema_values.append(round(ema, 2))
        
        return ema_values


class TradingStrategy:
    """交易策略基类"""
    
    def generate_signals(self, data: List[Dict]) -> List[int]:
        """生成交易信号"""
        raise NotImplementedError


class MAStrategy(TradingStrategy):
    """双均线策略"""
    
    def __init__(self, fast_period: int = 5, slow_period: int = 20):
        self.fast_period = fast_period
        self.slow_period = slow_period
    
    def generate_signals(self, data: List[Dict]) -> List[int]:
        """生成双均线交叉信号"""
        # 计算均线
        fast_ma = TechnicalIndicators.calculate_sma(data, self.fast_period)
        slow_ma = TechnicalIndicators.calculate_sma(data, self.slow_period)
        
        signals = []
        for i in range(len(data)):
            if fast_ma[i] is None or slow_ma[i] is None:
                signals.append(0)
            elif i == 0:
                signals.append(0)
            elif fast_ma[i-1] is None or slow_ma[i-1] is None:
                signals.append(0)
            else:
                # 金叉：买入
                if (fast_ma[i] > slow_ma[i] and 
                    fast_ma[i-1] <= slow_ma[i-1]):
                    signals.append(1)
                # 死叉：卖出
                elif (fast_ma[i] < slow_ma[i] and 
                      fast_ma[i-1] >= slow_ma[i-1]):
                    signals.append(-1)
                else:
                    signals.append(0)
        
        return signals


class RSIStrategy(TradingStrategy):
    """RSI策略"""
    
    def __init__(self, overbought: int = 70, oversold: int = 30, period: int = 14):
        self.overbought = overbought
        self.oversold = oversold
        self.period = period
    
    def generate_signals(self, data: List[Dict]) -> List[int]:
        """生成RSI信号"""
        rsi = TechnicalIndicators.calculate_rsi(data, self.period)
        
        signals = []
        for i in range(len(data)):
            if rsi[i] is None:
                signals.append(0)
            elif i == 0:
                signals.append(0)
            elif rsi[i-1] is None:
                signals.append(0)
            else:
                # 超卖买入
                if (rsi[i] < self.oversold and 
                    rsi[i-1] >= self.oversold):
                    signals.append(1)
                # 超买卖出
                elif (rsi[i] > self.overbought and 
                      rsi[i-1] <= self.overbought):
                    signals.append(-1)
                else:
                    signals.append(0)
        
        return signals


class BacktestEngine:
    """回测引擎"""
    
    def __init__(self, initial_capital: float = 100000.0):
        self.initial_capital = initial_capital
    
    def run_backtest(self, data: List[Dict], signals: List[int]) -> Dict:
        """运行回测"""
        capital = self.initial_capital
        position = 0  # 持仓数量
        trades = []
        portfolio_values = []
        
        for i in range(len(data)):
            price = data[i]['close']
            signal = signals[i]
            
            if signal == 1 and position == 0:  # 买入
                shares = int((capital * 0.95) // price)
                if shares > 0:
                    position = shares
                    capital = capital - shares * price
                    trades.append({
                        'date': data[i]['date'],
                        'action': '买入',
                        'price': price,
                        'shares': shares,
                        'capital': round(capital, 2)
                    })
            
            elif signal == -1 and position > 0:  # 卖出
                capital = capital + position * price
                trades.append({
                    'date': data[i]['date'],
                    'action': '卖出',
                    'price': price,
                    'shares': position,
                    'capital': round(capital, 2)
                })
                position = 0
            
            # 计算当前资产价值
            portfolio_value = capital + position * price
            portfolio_values.append(round(portfolio_value, 2))
        
        # 计算收益指标
        final_value = portfolio_values[-1]
        strategy_return = (final_value / self.initial_capital - 1) * 100
        
        # 买入持有收益
        buy_hold_return = (data[-1]['close'] / data[0]['close'] - 1) * 100
        
        # 计算最大回撤
        max_drawdown = self._calculate_max_drawdown(portfolio_values)
        
        # 计算胜率
        sell_trades = [t for t in trades if t['action'] == '卖出']
        win_count = sum(1 for t in sell_trades if t['capital'] > self.initial_capital)
        win_rate = (win_count / len(sell_trades) * 100) if sell_trades else 0
        
        return {
            'initial_capital': self.initial_capital,
            'final_capital': final_value,
            'strategy_return': strategy_return,
            'buy_and_hold_return': buy_hold_return,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'total_trades': len(trades),
            'trades': trades,
            'portfolio_values': portfolio_values
        }
    
    def _calculate_max_drawdown(self, values: List[float]) -> float:
        """计算最大回撤"""
        if not values:
            return 0.0
        
        peak = values[0]
        max_dd = 0.0
        
        for value in values:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak * 100
            if drawdown > max_dd:
                max_dd = drawdown
        
        return round(max_dd, 2)


class PerformanceReporter:
    """绩效报告生成器"""
    
    @staticmethod
    def print_report(result: Dict, strategy_name: str):
        """打印绩效报告"""
        print("\n" + "="*70)
        print(f"【{strategy_name}】量化策略绩效报告".center(70))
        print("="*70)
        
        print(f"\n初始资金: CNY {result['initial_capital']:,.2f}")
        print(f"最终资金: CNY {result['final_capital']:,.2f}")
        
        print(f"\n策略收益率: {result['strategy_return']:.2f}%")
        print(f"买入持有收益率: {result['buy_and_hold_return']:.2f}%")
        excess = result['strategy_return'] - result['buy_and_hold_return']
        print(f"超额收益: {excess:.2f}%")
        
        print(f"\n最大回撤: {result['max_drawdown']:.2f}%")
        print(f"胜率: {result['win_rate']:.2f}%")
        print(f"总交易次数: {result['total_trades']}")
        
        if result['trades']:
            print("\n" + "-"*70)
            print("交易记录:")
            print("-"*70)
            print(f"{'日期':<12} {'操作':<6} {'价格':<10} {'数量':<10} {'剩余资金'}")
            print("-"*70)
            for trade in result['trades']:
                print(f"{trade['date']:<12} {trade['action']:<6} "
                      f"CNY {trade['price']:<9.2f} {trade['shares']:<10} CNY {trade['capital']:,.2f}")
        
        print("\n" + "="*70)


class StockQuantAnalysis:
    """股票量化分析主类"""
    
    def __init__(self, initial_capital: float = 100000.0):
        self.initial_capital = initial_capital
        self.data_fetcher = StockDataFetcher()
        self.backtest_engine = BacktestEngine(initial_capital)
        self.reporter = PerformanceReporter()
    
    def run_analysis(self, strategy: TradingStrategy, data: List[Dict]) -> Dict:
        """运行完整分析流程"""
        print(f"\n{'='*70}")
        print(f"运行分析: {strategy.__class__.__name__}")
        print(f"{'='*70}")
        
        print("\n步骤1: 生成交易信号...")
        signals = strategy.generate_signals(data)
        
        buy_signals = sum(1 for s in signals if s == 1)
        sell_signals = sum(1 for s in signals if s == -1)
        print(f"  买入信号: {buy_signals} 次")
        print(f"  卖出信号: {sell_signals} 次")
        
        print("\n步骤2: 运行回测...")
        result = self.backtest_engine.run_backtest(data, signals)
        
        print("\n步骤3: 生成绩效报告...")
        self.reporter.print_report(result, strategy.__class__.__name__)
        
        return result


def main():
    """主函数"""
    print("\n" + "="*70)
    print("股票量化分析系统".center(70))
    print("="*70)
    
    # 创建分析实例
    analyzer = StockQuantAnalysis(initial_capital=100000.0)
    
    # 生成模拟数据
    print("\n正在生成模拟股票数据...")
    data = StockDataFetcher.generate_sample_data(days=500)
    print(f"数据生成完成，共 {len(data)} 条记录")
    
    # 测试双均线策略
    print("\n" + "#"*70)
    ma_strategy = MAStrategy(fast_period=5, slow_period=20)
    result_ma = analyzer.run_analysis(ma_strategy, data)
    
    # 测试RSI策略
    print("\n" + "#"*70)
    rsi_strategy = RSIStrategy(overbought=70, oversold=30, period=14)
    result_rsi = analyzer.run_analysis(rsi_strategy, data)
    
    # 策略对比
    print("\n" + "#"*70)
    print("策略对比总结".center(70))
    print("#"*70)
    print(f"\n双均线策略:")
    print(f"  收益率: {result_ma['strategy_return']:.2f}%")
    print(f"  最大回撤: {result_ma['max_drawdown']:.2f}%")
    print(f"  胜率: {result_ma['win_rate']:.2f}%")
    
    print(f"\nRSI策略:")
    print(f"  收益率: {result_rsi['strategy_return']:.2f}%")
    print(f"  最大回撤: {result_rsi['max_drawdown']:.2f}%")
    print(f"  胜率: {result_rsi['win_rate']:.2f}%")
    
    print("\n结论:")
    if result_ma['strategy_return'] > result_rsi['strategy_return']:
        print("  ★ 双均线策略表现更优！")
    else:
        print("  ★ RSI策略表现更优！")
    
    print("\n" + "="*70)
    print("分析完成！".center(70))
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
