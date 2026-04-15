# 股票量化交易软件

## 项目简介

这是一套完整的股票量化交易软件，实现了全市场股票数据自动抓取、行业筛选、股票推荐系统、策略构建与回测等功能。系统支持每日自动更新数据，为每个推荐提供详细的数据支撑，并具备直观的可视化界面。

## 核心功能

### 1. 全市场数据自动抓取
- 支持A股全市场实时数据获取
- 使用AkShare API获取股票数据
- 自动缓存机制，提高数据获取效率
- 批量并发获取，支持多线程加速

### 2. 行业分类与股票筛选
- 基于申万行业分类标准
- 多维度筛选：市值、市盈率、市净率等
- 排除ST股票和停牌股票
- 行业表现分析

### 3. 智能股票推荐引擎
- 综合评分系统，包含四个维度：
  - **技术面评分** (40%)：趋势、动量、波动性、RSI等
  - **基本面评分** (30%)：市盈率、市净率、ROE、营收增长等
  - **情绪面评分** (20%)：涨跌幅、成交量等
  - **动量评分** (10%)：多周期收益率
- 按行业分组排名，每个行业取前N名
- 全市场Top50股票推荐
- 详细的推荐报告和数据支撑

### 4. 策略构建与回测
- 内置多种经典交易策略：
  - 双均线策略
  - RSI策略
  - MACD策略
  - 布林带策略
  - 多指标组合策略
- 完整的回测引擎
- 绩效评估指标：收益率、夏普比率、最大回撤、胜率等
- 策略对比分析

### 5. 可视化界面
- 基于PyQt5的图形用户界面
- 直观的操作流程
- 实时进度显示
- 交互式图表展示

### 6. 定时任务调度
- 每日收盘后自动更新数据
- 自动生成每日推荐
- 可配置的执行时间

## 项目结构

```
股票量化相关/
├── config.py                    # 配置文件
├── data_fetcher.py              # 数据获取模块
├── stock_screening.py          # 股票筛选模块
├── stock_recommender.py        # 股票推荐引擎
├── strategy_backtest.py        # 策略回测模块
├── gui_interface.py            # GUI界面
├── scheduler.py                # 定时任务调度
├── main.py                     # 主程序入口
├── requirements.txt            # 依赖包列表
├── data/                       # 数据目录
│   ├── stock_data/            # 股票数据
│   ├── cache/                 # 缓存数据
│   ├── results/               # 结果数据
│   └── logs/                  # 日志文件
└── README.md                   # 项目说明
```

## 安装与配置

### 1. 安装依赖

```bash
cd 股票量化相关
pip install -r requirements.txt
```

### 2. 配置文件说明

编辑 `config.py` 文件，根据需要调整配置：

```python
# 数据源配置
DATA_SOURCES = {
    'tushare': {
        'enabled': True,
        'token': 'your_token_here',  # 如需使用Tushare，请填写
    },
    'akshare': {
        'enabled': True,  # 推荐使用AkShare
    }
}

# 数据更新配置
UPDATE_CONFIG = {
    'update_time': '15:30',  # 每日收盘后更新
    'auto_update': True
}

# 推荐系统权重配置
RECOMMENDATION_CONFIG = {
    'weight_technical': 0.4,
    'weight_fundamental': 0.3,
    'weight_sentiment': 0.2,
    'weight_momentum': 0.1,
    'top_n': 50
}
```

### 3. 初始化数据目录

首次运行前，系统会自动创建以下目录：
- `data/stock_data/` - 股票数据存储
- `data/cache/` - 缓存数据
- `data/results/` - 回测结果
- `data/logs/` - 日志文件

## 使用方法

### 方法一：使用GUI界面（推荐）

```bash
python gui_interface.py
```

GUI界面提供以下功能标签页：

1. **股票推荐**
   - 设置推荐参数
   - 生成股票推荐
   - 查看详细结果

2. **策略回测**
   - 选择交易策略
   - 设置回测参数
   - 查看回测结果和图表

3. **策略比较**
   - 比较多个策略
   - 查看性能对比

4. **数据管理**
   - 更新市场数据
   - 查看数据状态

5. **设置**
   - 调整推荐权重
   - 配置系统参数

### 方法二：命令行使用

```python
from data_fetcher import DataFetcher
from stock_recommender import StockRecommender
from strategy_backtest import (
    BacktestEngine, MAStrategy, RSIStrategy
)

# 1. 初始化
fetcher = DataFetcher(use_akshare=True)
recommender = StockRecommender(fetcher)

# 2. 生成股票推荐
stock_scores, report = recommender.get_full_market_recommendations(
    update_data=True,
    top_n=50
)

# 3. 打印推荐结果
recommender.print_recommendations(stock_scores, top_n=20)

# 4. 运行回测
engine = BacktestEngine(initial_capital=100000)
data = fetcher.get_stock_daily_data('600519.SH')
strategy = MAStrategy()
result = engine.run_backtest(strategy, data)

# 5. 查看回测报告
from strategy_backtest import BacktestReport
report_text = BacktestReport.generate_report(result)
print(report_text)
```

### 方法三：启动定时任务

```python
from scheduler import TaskScheduler
from data_fetcher import DataFetcher
from stock_recommender import StockRecommender

# 初始化
fetcher = DataFetcher(use_akshare=True)
recommender = StockRecommender(fetcher)
scheduler = TaskScheduler(fetcher, recommender)

# 启动调度器（后台运行）
scheduler.start()

# 保持程序运行
import time
while True:
    time.sleep(1)
```

## 推荐评分说明

### 综合评分计算

总分 = 技术面评分 × 0.4 + 基本面评分 × 0.3 + 情绪面评分 × 0.2 + 动量评分 × 0.1

### 技术面评分 (0-100分)

**趋势评分** (权重30%)
- 价格在5日、10日、20日均线上方得分较高

**动量评分** (权重30%)
- 5日、10日、20日涨幅适中给分过高

**波动性评分** (权重20%)
- 年化波动率在15%-35%为最优

**RSI评分** (权重20%)
- RSI在30-50区间为最优

### 基本面评分 (0-100分)

**市盈率评分**
- 10-25倍：90分
- 25-35倍：75分
- 5-10倍：80分

**市净率评分**
- 1-3倍：85分
- 3-5倍：70分

**市值评分**
- 50-500亿元：85分

**财务指标**
- ROE ≥ 15%：90分
- 营收增长 10%-30%：85分

### 推荐等级

- **85分以上**：强烈推荐
- **75-85分**：推荐
- **65-75分**：一般推荐
- **55-65分**：中性
- **55分以下**：不推荐

## 自定义策略开发

创建自定义策略，继承 `BaseStrategy` 类：

```python
from strategy_backtest import BaseStrategy
import pandas as pd

class MyCustomStrategy(BaseStrategy):
    """自定义策略"""
    
    def __init__(self, param1, param2):
        super().__init__('自定义策略')
        self.param1 = param1
        self.param2 = param2
        self.set_parameters(param1=param1, param2=param2)
    
    def calculate_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """计算技术指标"""
        df = data.copy()
        # 在这里计算你的指标
        return df
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """生成交易信号"""
        df = self.calculate_indicators(data)
        df['signal'] = 0
        
        # 在这里实现你的交易逻辑
        # signal = 1: 买入
        # signal = -1: 卖出
        # signal = 0: 持有
        
        return df

# 使用自定义策略
strategy = MyCustomStrategy(param1=10, param2=20)
result = engine.run_backtest(strategy, data)
```

## 性能指标说明

### 回测指标

- **总收益率**：整个回测期间的总收益百分比
- **年化收益率**：折算为年化收益率
- **最大回撤**：最大资产回撤百分比
- **夏普比率**：风险调整后的收益指标
- **胜率**：盈利交易占总交易的百分比
- **超额收益**：策略收益相对买入持有的超额部分

### 注意事项

1. **数据更新**
   - 建议每日收盘后（15:30后）更新数据
   - 数据更新时间约5-10分钟

2. **回测限制**
   - 历史数据有限，回测结果仅供参考
   - 未考虑交易滑点和手续费对实盘的影响
   - 过去表现不代表未来收益

3. **风险提示**
   - 股市有风险，投资需谨慎
   - 本软件仅供学习研究使用
   - 实盘交易请自行承担风险

## 常见问题

### Q1: 为什么有些股票没有数据？

A: 可能的原因：
- 股票停牌
- 数据源暂时无法获取
- 网络连接问题

### Q2: 如何调整推荐权重？

A: 在GUI界面的"设置"标签页中，可以调整四个维度的权重值。

### Q3: 回测结果与实际差距很大？

A: 这是正常的，原因包括：
- 回测未考虑实际交易成本
- 市场环境变化
- 策略过拟合

### Q4: 可以同时分析港股和美股吗？

A: 当前版本主要支持A股，后续版本会扩展支持其他市场。

## 更新日志

### v1.0.0 (2024-03-23)
- 初始版本发布
- 实现全市场数据抓取
- 实现股票推荐引擎
- 实现策略回测功能
- 实现GUI界面
- 实现定时任务调度

## 技术支持

如有问题或建议，请通过以下方式联系：
- 提交Issue
- 发送邮件

## 许可证

本项目仅供学习研究使用，请勿用于商业目的。

## 免责声明

本软件所提供的数据、分析和建议仅供参考，不构成任何投资建议。股市有风险，投资需谨慎。使用本软件所产生的一切后果，使用者自行承担。
