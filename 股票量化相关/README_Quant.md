# 股票量化分析系统使用说明

## 功能概述

本系统提供完整的股票量化分析功能，包括：

1. **数据获取**：支持生成模拟数据或从CSV文件读取真实数据
2. **技术指标计算**：移动平均线(SMA/EMA)、RSI、MACD、布林带等
3. **交易策略**：双均线策略、RSI策略，易于扩展新策略
4. **回测引擎**：完整的策略回测和绩效评估
5. **可视化**：股价走势、技术指标、交易信号、资产曲线等

## 安装依赖

```bash
pip install -r requirements_quant.txt
```

## 使用方法

### 基本使用

```python
from 股票量化交易分析系统 import StockQuantAnalysis, MAStrategy, RSIStrategy

# 创建分析实例
analyzer = StockQuantAnalysis(initial_capital=100000.0)

# 使用双均线策略
ma_strategy = MAStrategy(fast_period=5, slow_period=20)
result = analyzer.run_analysis(ma_strategy, data_source='generate')

# 使用RSI策略
rsi_strategy = RSIStrategy(overbought=70, oversold=30, period=14)
result = analyzer.run_analysis(rsi_strategy, data_source='generate')
```

### 使用真实数据

```python
# 从CSV文件读取
result = analyzer.run_analysis(
    strategy=ma_strategy,
    data_source='csv',
    file_path='600519_股票数据.csv'
)
```

## 自定义策略

继承`TradingStrategy`类并实现`generate_signals`方法：

```python
from 股票量化交易分析系统 import TradingStrategy


class MyCustomStrategy(TradingStrategy):
    def __init__(self, param1, param2):
        self.param1 = param1
        self.param2 = param2

    def generate_signals(self, data):
        df = data.copy()
        df['signal'] = 0

        # 在这里实现你的策略逻辑
        # signal = 1: 买入
        # signal = -1: 卖出
        # signal = 0: 持有

        return df


# 使用自定义策略
my_strategy = MyCustomStrategy(param1=10, param2=20)
result = analyzer.run_analysis(my_strategy)
```

## 添加新指标

在`TechnicalIndicators`类中添加新方法：

```python
@staticmethod
def your_indicator(data, period):
    # 计算你的指标
    return result
```

## 输出说明

程序会生成以下文件：
- `price_and_indicators.png`: 股价和技术指标图表
- `backtest_results.png`: 回测结果和资产曲线

绩效报告包括：
- 策略收益率 vs 买入持有收益率
- 最大回撤
- 夏普比率
- 胜率
- 交易次数
- 详细交易记录

## 扩展真实数据源

如需接入真实API（如Tushare、AKShare等），修改`StockDataFetcher`类：

```python
@staticmethod
def fetch_from_api(symbol, start_date, end_date):
    import tushare as ts
    
    pro = ts.pro_api('your_token')
    df = pro.daily(ts_code=symbol, start_date=start_date, end_date=end_date)
    
    # 数据格式转换
    df['date'] = pd.to_datetime(df['trade_date'])
    df = df[['date', 'open', 'high', 'low', 'close', 'volume']]
    df.set_index('date', inplace=True)
    
    return df
```
