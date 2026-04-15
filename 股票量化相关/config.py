"""
股票量化交易软件 - 配置文件
"""
import os

# 项目根目录
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# 数据目录
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
STOCK_DATA_DIR = os.path.join(DATA_DIR, 'stock_data')
CACHE_DIR = os.path.join(DATA_DIR, 'cache')
RESULTS_DIR = os.path.join(DATA_DIR, 'results')
CONFIG_DIR = os.path.join(PROJECT_ROOT, 'config')

# 创建必要的目录
for dir_path in [DATA_DIR, STOCK_DATA_DIR, CACHE_DIR, RESULTS_DIR, CONFIG_DIR]:
    os.makedirs(dir_path, exist_ok=True)

# 数据源配置
DATA_SOURCES = {
    'tushare': {
        'enabled': True,
        'token': '',  # 需要在配置文件中填写
        'api_url': 'http://api.tushare.pro'
    },
    'akshare': {
        'enabled': True,
        'api_url': 'https://akshare.akfamily.xyz'
    }
}

# 数据更新配置
UPDATE_CONFIG = {
    'update_time': '15:30',  # 每日收盘后更新
    'update_interval_hours': 24,  # 数据更新间隔
    'auto_update': True  # 自动更新开关
}

# 股票筛选配置
SCREENING_CONFIG = {
    'top_n_per_industry': 10,  # 每个行业选出的股票数量
    'min_market_cap': 10,  # 最小市值(亿元)
    'min_trading_days': 60,  # 最少交易日
    'max_st': True  # 是否排除ST股票
}

# 回测配置
BACKTEST_CONFIG = {
    'initial_capital': 1000000,  # 初始资金
    'commission_rate': 0.0003,  # 手续费率
    'slippage': 0.0001,  # 滑点
    'position_size': 0.1,  # 单只股票最大仓位(10%)
}

# 技术指标配置
INDICATOR_CONFIG = {
    'ma_periods': [5, 10, 20, 60],  # 移动平均线周期
    'rsi_period': 14,
    'macd_fast': 12,
    'macd_slow': 26,
    'macd_signal': 9,
    'bb_period': 20,
    'bb_std': 2.0
}

# 推荐系统配置
RECOMMENDATION_CONFIG = {
    'weight_technical': 0.4,  # 技术面权重
    'weight_fundamental': 0.3,  # 基本面权重
    'weight_sentiment': 0.2,  # 情绪面权重
    'weight_momentum': 0.1,  # 动量因子权重
    'top_n': 50  # 推荐股票数量
}

# 日志配置
LOG_CONFIG = {
    'log_dir': os.path.join(DATA_DIR, 'logs'),
    'log_level': 'INFO',
    'log_file': 'quant_trading.log',
    'max_bytes': 10 * 1024 * 1024,  # 10MB
    'backup_count': 5
}

# GUI配置
GUI_CONFIG = {
    'window_size': (1400, 900),
    'theme': 'default',
    'refresh_interval': 30,  # 界面刷新间隔(秒)
    'chart_style': 'dark'  # 图表样式
}

# 行业分类(申万一级行业)
INDUSTRY_CLASSIFICATION = {
    '农林牧渔': 'Agriculture',
    '采掘': 'Mining',
    '化工': 'Chemicals',
    '钢铁': 'Steel',
    '有色金属': 'Nonferrous Metals',
    '电子': 'Electronics',
    '汽车': 'Automotive',
    '家用电器': 'Home Appliances',
    '食品饮料': 'Food & Beverage',
    '纺织服装': 'Textiles',
    '轻工制造': 'Light Manufacturing',
    '医药生物': 'Pharmaceuticals',
    '公用事业': 'Utilities',
    '交通运输': 'Transportation',
    '房地产': 'Real Estate',
    '商业贸易': 'Commerce',
    '休闲服务': 'Leisure Services',
    '综合': 'Comprehensive',
    '建筑材料': 'Building Materials',
    '建筑装饰': 'Construction & Decoration',
    '电气设备': 'Electrical Equipment',
    '国防军工': 'Defense',
    '计算机': 'Computer',
    '传媒': 'Media',
    '通信': 'Communications',
    '银行': 'Banking',
    '非银金融': 'Non-banking Financial',
    '机械设备': 'Machinery'
}
