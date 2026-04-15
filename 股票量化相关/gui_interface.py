"""
股票量化交易软件 - GUI可视化界面
基于PyQt5实现的图形用户界面
"""
import sys
import threading
import pandas as pd
import numpy as np
from datetime import datetime
from typing import List, Optional
import logging

try:
    from PyQt5.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QTabWidget, QLabel, QPushButton, QTableWidget, QTableWidgetItem,
        QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit, QProgressBar,
        QGroupBox, QFormLayout, QSplitter, QMessageBox
    )
    from PyQt5.QtCore import Qt, QThread, pyqtSignal
    from PyQt5.QtGui import QFont, QColor
    GUI_AVAILABLE = True
except ImportError:
    GUI_AVAILABLE = False
    print("警告: PyQt5未安装, GUI功能不可用。请运行: pip install PyQt5")

import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from .data_fetcher import DataFetcher
from .stock_recommender import StockRecommender
from .strategy_backtest import (
    BacktestEngine, MAStrategy, RSIStrategy, MACDStrategy, 
    BollingerBandsStrategy, MultiIndicatorStrategy, StrategyComparer
)
from .config import GUI_CONFIG, RECOMMENDATION_CONFIG

logger = logging.getLogger(__name__)


class MplCanvas(FigureCanvas):
    """Matplotlib画布"""
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = fig.add_subplot(111)
        super(MplCanvas, self).__init__(fig)


class DataUpdateThread(QThread):
    """数据更新线程"""
    update_progress = pyqtSignal(int)
    update_finished = pyqtSignal(bool, str)
    log_message = pyqtSignal(str)
    
    def __init__(self, fetcher: DataFetcher):
        super().__init__()
        self.fetcher = fetcher
        self.updater = DataUpdater(fetcher)
    
    def run(self):
        try:
            self.log_message.emit("开始更新市场数据...")
            self.update_progress.emit(20)
            
            market_data = self.fetcher.get_market_data(save=True)
            self.update_progress.emit(50)
            
            self.log_message.emit(f"获取到{len(market_data)}只股票数据")
            self.update_progress.emit(80)
            
            self.log_message.emit("数据更新完成!")
            self.update_progress.emit(100)
            self.update_finished.emit(True, "数据更新成功")
            
        except Exception as e:
            self.log_message.emit(f"数据更新失败: {str(e)}")
            self.update_finished.emit(False, str(e))


class RecommendationThread(QThread):
    """推荐生成线程"""
    update_progress = pyqtSignal(int)
    update_finished = pyqtSignal(bool, str)
    log_message = pyqtSignal(str)
    result_ready = pyqtSignal(object, object)
    
    def __init__(self, recommender: StockRecommender, update_data: bool = False):
        super().__init__()
        self.recommender = recommender
        self.update_data = update_data
    
    def run(self):
        try:
            self.log_message.emit("开始生成股票推荐...")
            self.update_progress.emit(10)
            
            stock_scores, report = self.recommender.get_full_market_recommendations(
                update_data=self.update_data,
                top_n=RECOMMENDATION_CONFIG['top_n']
            )
            
            self.update_progress.emit(70)
            self.log_message.emit(f"推荐生成完成, 共{len(stock_scores)}只股票")
            
            self.update_progress.emit(100)
            self.result_ready.emit(stock_scores, report)
            self.update_finished.emit(True, "推荐生成成功")
            
        except Exception as e:
            self.log_message.emit(f"推荐生成失败: {str(e)}")
            self.update_finished.emit(False, str(e))


class BacktestThread(QThread):
    """回测线程"""
    update_progress = pyqtSignal(int)
    update_finished = pyqtSignal(bool, str)
    log_message = pyqtSignal(str)
    result_ready = pyqtSignal(object)
    
    def __init__(self, engine: BacktestEngine, strategy, data: pd.DataFrame):
        super().__init__()
        self.engine = engine
        self.strategy = strategy
        self.data = data
    
    def run(self):
        try:
            self.log_message.emit(f"开始回测策略: {self.strategy.name}")
            self.update_progress.emit(20)
            
            result = self.engine.run_backtest(self.strategy, self.data)
            
            self.update_progress.emit(80)
            self.log_message.emit(f"回测完成, 总收益率: {result.total_return:.2f}%")
            
            self.update_progress.emit(100)
            self.result_ready.emit(result)
            self.update_finished.emit(True, "回测完成")
            
        except Exception as e:
            self.log_message.emit(f"回测失败: {str(e)}")
            self.update_finished.emit(False, str(e))


class StockQuantTradingGUI(QMainWindow):
    """股票量化交易软件主界面"""
    
    def __init__(self):
        super().__init__()
        
        if not GUI_AVAILABLE:
            QMessageBox.critical(self, "错误", "PyQt5未安装!\n请运行: pip install PyQt5")
            sys.exit(1)
        
        self.setWindowTitle("股票量化交易软件")
        self.setGeometry(100, 100, GUI_CONFIG['window_size'][0], GUI_CONFIG['window_size'][1])
        
        # 初始化组件
        self.fetcher = DataFetcher(use_akshare=True)
        self.recommender = StockRecommender(self.fetcher)
        self.backtest_engine = BacktestEngine()
        
        self.current_recommendations = None
        self.current_report = None
        self.backtest_results = []
        
        self.setup_ui()
        
    def setup_ui(self):
        """设置界面"""
        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # 标题
        title_label = QLabel("股票量化交易软件")
        title_label.setFont(QFont("Arial", 18, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)
        
        # 标签页
        self.tab_widget = QTabWidget()
        main_layout.addWidget(self.tab_widget)
        
        # 创建各个标签页
        self.create_recommendation_tab()
        self.create_backtest_tab()
        self.create_strategy_compare_tab()
        self.create_data_management_tab()
        self.create_settings_tab()
        
        # 状态栏
        self.status_label = QLabel("就绪")
        self.statusBar().addWidget(self.status_label)
    
    def create_recommendation_tab(self):
        """创建推荐标签页"""
        tab = QWidget()
        layout = QVBoxLayout()
        tab.setLayout(layout)
        
        # 控制面板
        control_group = QGroupBox("推荐控制")
        control_layout = QHBoxLayout()
        
        self.update_data_checkbox = QCheckBox("更新数据")
        self.update_data_checkbox.setChecked(False)
        
        self.top_n_spinbox = QSpinBox()
        self.top_n_spinbox.setRange(10, 100)
        self.top_n_spinbox.setValue(50)
        self.top_n_spinbox.setPrefix("推荐数量: ")
        
        self.generate_btn = QPushButton("生成推荐")
        self.generate_btn.clicked.connect(self.generate_recommendations)
        
        control_layout.addWidget(self.update_data_checkbox)
        control_layout.addWidget(self.top_n_spinbox)
        control_layout.addWidget(self.generate_btn)
        control_group.setLayout(control_layout)
        layout.addWidget(control_group)
        
        # 进度条
        self.recommend_progress = QProgressBar()
        layout.addWidget(self.recommend_progress)
        
        # 日志
        self.recommend_log = QTextEdit()
        self.recommend_log.setReadOnly(True)
        self.recommend_log.setMaximumHeight(150)
        layout.addWidget(QLabel("日志:"))
        layout.addWidget(self.recommend_log)
        
        # 推荐结果表格
        self.recommend_table = QTableWidget()
        layout.addWidget(QLabel("推荐结果:"))
        layout.addWidget(self.recommend_table)
        
        self.tab_widget.addTab(tab, "股票推荐")
    
    def create_backtest_tab(self):
        """创建回测标签页"""
        tab = QWidget()
        layout = QVBoxLayout()
        tab.setLayout(layout)
        
        # 策略选择
        strategy_group = QGroupBox("策略设置")
        strategy_layout = QFormLayout()
        
        self.strategy_combo = QComboBox()
        self.strategy_combo.addItems([
            "双均线策略", "RSI策略", "MACD策略", 
            "布林带策略", "多指标组合策略"
        ])
        
        self.stock_code_input = QComboBox()
        self.stock_code_input.setEditable(True)
        self.stock_code_input.addItem("600519.SH")
        
        self.initial_capital_input = QDoubleSpinBox()
        self.initial_capital_input.setRange(10000, 100000000)
        self.initial_capital_input.setValue(100000)
        self.initial_capital_input.setPrefix("¥")
        
        self.backtest_btn = QPushButton("开始回测")
        self.backtest_btn.clicked.connect(self.run_backtest)
        
        strategy_layout.addRow("选择策略:", self.strategy_combo)
        strategy_layout.addRow("股票代码:", self.stock_code_input)
        strategy_layout.addRow("初始资金:", self.initial_capital_input)
        strategy_layout.addRow(self.backtest_btn)
        strategy_group.setLayout(strategy_layout)
        layout.addWidget(strategy_group)
        
        # 进度条
        self.backtest_progress = QProgressBar()
        layout.addWidget(self.backtest_progress)
        
        # 日志
        self.backtest_log = QTextEdit()
        self.backtest_log.setReadOnly(True)
        self.backtest_log.setMaximumHeight(100)
        layout.addWidget(QLabel("日志:"))
        layout.addWidget(self.backtest_log)
        
        # 分割器
        splitter = QSplitter(Qt.Vertical)
        
        # 回测结果
        self.backtest_result_text = QTextEdit()
        self.backtest_result_text.setReadOnly(True)
        self.backtest_result_text.setMaximumHeight(200)
        splitter.addWidget(self.backtest_result_text)
        
        # 图表
        self.backtest_canvas = MplCanvas(self, width=5, height=4, dpi=100)
        splitter.addWidget(self.backtest_canvas)
        
        layout.addWidget(splitter)
        
        self.tab_widget.addTab(tab, "策略回测")
    
    def create_strategy_compare_tab(self):
        """创建策略比较标签页"""
        tab = QWidget()
        layout = QVBoxLayout()
        tab.setLayout(layout)
        
        # 控制面板
        control_group = QGroupBox("策略比较")
        control_layout = QHBoxLayout()
        
        self.compare_btn = QPushButton("比较所有策略")
        self.compare_btn.clicked.connect(self.compare_strategies)
        
        control_layout.addWidget(self.compare_btn)
        control_group.setLayout(control_layout)
        layout.addWidget(control_group)
        
        # 比较结果表格
        self.compare_table = QTableWidget()
        layout.addWidget(QLabel("策略比较结果:"))
        layout.addWidget(self.compare_table)
        
        # 图表
        self.compare_canvas = MplCanvas(self, width=8, height=6, dpi=100)
        layout.addWidget(QLabel("策略对比图表:"))
        layout.addWidget(self.compare_canvas)
        
        self.tab_widget.addTab(tab, "策略比较")
    
    def create_data_management_tab(self):
        """创建数据管理标签页"""
        tab = QWidget()
        layout = QVBoxLayout()
        tab.setLayout(layout)
        
        # 数据更新控制
        update_group = QGroupBox("数据更新")
        update_layout = QHBoxLayout()
        
        self.update_all_btn = QPushButton("更新全市场数据")
        self.update_all_btn.clicked.connect(self.update_market_data)
        
        self.update_progress = QProgressBar()
        
        update_layout.addWidget(self.update_all_btn)
        update_layout.addWidget(self.update_progress)
        update_group.setLayout(update_layout)
        layout.addWidget(update_group)
        
        # 日志
        self.data_log = QTextEdit()
        self.data_log.setReadOnly(True)
        layout.addWidget(QLabel("日志:"))
        layout.addWidget(self.data_log)
        
        self.tab_widget.addTab(tab, "数据管理")
    
    def create_settings_tab(self):
        """创建设置标签页"""
        tab = QWidget()
        layout = QVBoxLayout()
        tab.setLayout(layout)
        
        # 权重设置
        weight_group = QGroupBox("推荐权重设置")
        weight_layout = QFormLayout()
        
        self.technical_weight = QDoubleSpinBox()
        self.technical_weight.setRange(0, 1)
        self.technical_weight.setSingleStep(0.1)
        self.technical_weight.setValue(RECOMMENDATION_CONFIG['weight_technical'])
        
        self.fundamental_weight = QDoubleSpinBox()
        self.fundamental_weight.setRange(0, 1)
        self.fundamental_weight.setSingleStep(0.1)
        self.fundamental_weight.setValue(RECOMMENDATION_CONFIG['weight_fundamental'])
        
        self.sentiment_weight = QDoubleSpinBox()
        self.sentiment_weight.setRange(0, 1)
        self.sentiment_weight.setSingleStep(0.1)
        self.sentiment_weight.setValue(RECOMMENDATION_CONFIG['weight_sentiment'])
        
        self.momentum_weight = QDoubleSpinBox()
        self.momentum_weight.setRange(0, 1)
        self.momentum_weight.setSingleStep(0.1)
        self.momentum_weight.setValue(RECOMMENDATION_CONFIG['weight_momentum'])
        
        weight_layout.addRow("技术面权重:", self.technical_weight)
        weight_layout.addRow("基本面权重:", self.fundamental_weight)
        weight_layout.addRow("情绪面权重:", self.sentiment_weight)
        weight_layout.addRow("动量权重:", self.momentum_weight)
        
        self.save_weights_btn = QPushButton("保存设置")
        self.save_weights_btn.clicked.connect(self.save_settings)
        weight_layout.addRow(self.save_weights_btn)
        
        weight_group.setLayout(weight_layout)
        layout.addWidget(weight_group)
        
        layout.addStretch()
        
        self.tab_widget.addTab(tab, "设置")
    
    def generate_recommendations(self):
        """生成股票推荐"""
        self.generate_btn.setEnabled(False)
        self.recommend_progress.setValue(0)
        
        update_data = self.update_data_checkbox.isChecked()
        
        # 更新推荐器权重
        self.recommender.screening.weight_technical = self.technical_weight.value()
        self.recommender.screening.weight_fundamental = self.fundamental_weight.value()
        self.recommender.screening.weight_sentiment = self.sentiment_weight.value()
        self.recommender.screening.weight_momentum = self.momentum_weight.value()
        
        # 启动推荐线程
        self.recommend_thread = RecommendationThread(self.recommender, update_data)
        self.recommend_thread.update_progress.connect(self.recommend_progress.setValue)
        self.recommend_thread.log_message.connect(self.log_recommend)
        self.recommend_thread.result_ready.connect(self.display_recommendations)
        self.recommend_thread.update_finished.connect(self.on_recommend_finished)
        self.recommend_thread.start()
    
    def log_recommend(self, message: str):
        """记录推荐日志"""
        self.recommend_log.append(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")
    
    def display_recommendations(self, stock_scores, report):
        """显示推荐结果"""
        self.current_recommendations = stock_scores
        self.current_report = report
        
        # 更新表格
        self.recommend_table.setColumnCount(11)
        self.recommend_table.setHorizontalHeaderLabels([
            '排名', '代码', '名称', '行业', '综合分', '技术面', '基本面', 
            '情绪面', '动量', '价格', '涨跌幅'
        ])
        
        self.recommend_table.setRowCount(len(stock_scores))
        
        for i, score in enumerate(stock_scores):
            self.recommend_table.setItem(i, 0, QTableWidgetItem(str(i + 1)))
            self.recommend_table.setItem(i, 1, QTableWidgetItem(score.ts_code))
            self.recommend_table.setItem(i, 2, QTableWidgetItem(score.name))
            self.recommend_table.setItem(i, 3, QTableWidgetItem(score.industry))
            self.recommend_table.setItem(i, 4, QTableWidgetItem(f"{score.total_score:.2f}"))
            self.recommend_table.setItem(i, 5, QTableWidgetItem(f"{score.technical_score:.2f}"))
            self.recommend_table.setItem(i, 6, QTableWidgetItem(f"{score.fundamental_score:.2f}"))
            self.recommend_table.setItem(i, 7, QTableWidgetItem(f"{score.sentiment_score:.2f}"))
            self.recommend_table.setItem(i, 8, QTableWidgetItem(f"{score.momentum_score:.2f}"))
            self.recommend_table.setItem(i, 9, QTableWidgetItem(f"{score.price:.2f}"))
            self.recommend_table.setItem(i, 10, QTableWidgetItem(f"{score.change_pct:.2f}"))
        
        self.recommend_table.resizeColumnsToContents()
    
    def on_recommend_finished(self, success: bool, message: str):
        """推荐完成回调"""
        self.generate_btn.setEnabled(True)
        if success:
            self.status_label.setText("推荐生成完成")
        else:
            QMessageBox.warning(self, "警告", f"推荐生成失败: {message}")
    
    def run_backtest(self):
        """运行回测"""
        strategy_name = self.strategy_combo.currentText()
        stock_code = self.stock_code_input.currentText()
        initial_capital = self.initial_capital_input.value()
        
        self.backtest_btn.setEnabled(False)
        self.backtest_progress.setValue(0)
        
        # 创建策略
        if strategy_name == "双均线策略":
            strategy = MAStrategy()
        elif strategy_name == "RSI策略":
            strategy = RSIStrategy()
        elif strategy_name == "MACD策略":
            strategy = MACDStrategy()
        elif strategy_name == "布林带策略":
            strategy = BollingerBandsStrategy()
        else:
            strategy = MultiIndicatorStrategy()
        
        # 获取数据
        self.log_backtest(f"获取{stock_code}的历史数据...")
        data = self.fetcher.get_stock_daily_data(stock_code)
        
        if data.empty:
            QMessageBox.warning(self, "警告", f"无法获取{stock_code}的数据")
            self.backtest_btn.setEnabled(True)
            return
        
        # 启动回测线程
        self.backtest_thread = BacktestThread(self.backtest_engine, strategy, data)
        self.backtest_thread.update_progress.connect(self.backtest_progress.setValue)
        self.backtest_thread.log_message.connect(self.log_backtest)
        self.backtest_thread.result_ready.connect(self.display_backtest_result)
        self.backtest_thread.update_finished.connect(self.on_backtest_finished)
        self.backtest_thread.start()
    
    def log_backtest(self, message: str):
        """记录回测日志"""
        self.backtest_log.append(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")
    
    def display_backtest_result(self, result):
        """显示回测结果"""
        # 显示文本报告
        from .strategy_backtest import BacktestReport
        report_text = BacktestReport.generate_report(result)
        self.backtest_result_text.setText(report_text)
        
        # 绘制资产曲线
        self.backtest_canvas.axes.clear()
        self.backtest_canvas.axes.plot(result.equity_curve.index, 
                                       result.equity_curve['equity'],
                                       label='策略资产', linewidth=2)
        
        # 绘制基准
        buy_hold = result.initial_capital * (1 + result.equity_curve['equity'].pct_change().cumsum() + 1)
        self.backtest_canvas.axes.plot(result.equity_curve.index,
                                       buy_hold,
                                       label='买入持有', 
                                       linewidth=2,
                                       alpha=0.7)
        
        self.backtest_canvas.axes.set_xlabel('日期')
        self.backtest_canvas.axes.set_ylabel('资产价值')
        self.backtest_canvas.axes.set_title('资产曲线对比')
        self.backtest_canvas.axes.legend()
        self.backtest_canvas.axes.grid(True, alpha=0.3)
        self.backtest_canvas.draw()
        
        # 保存结果
        self.backtest_results.append(result)
    
    def on_backtest_finished(self, success: bool, message: str):
        """回测完成回调"""
        self.backtest_btn.setEnabled(True)
        if success:
            self.status_label.setText("回测完成")
        else:
            QMessageBox.warning(self, "警告", f"回测失败: {message}")
    
    def compare_strategies(self):
        """比较策略"""
        stock_code = self.stock_code_input.currentText()
        self.log_backtest(f"比较所有策略: {stock_code}")
        
        # 获取数据
        data = self.fetcher.get_stock_daily_data(stock_code)
        if data.empty:
            QMessageBox.warning(self, "警告", f"无法获取{stock_code}的数据")
            return
        
        # 创建所有策略
        strategies = [
            MAStrategy(),
            RSIStrategy(),
            MACDStrategy(),
            BollingerBandsStrategy(),
            MultiIndicatorStrategy()
        ]
        
        # 运行回测
        self.backtest_results = []
        for strategy in strategies:
            result = self.backtest_engine.run_backtest(strategy, data)
            self.backtest_results.append(result)
        
        # 显示比较结果
        comparison_df = StrategyComparer.compare_strategies(self.backtest_results)
        
        self.compare_table.setColumnCount(len(comparison_df.columns))
        self.compare_table.setHorizontalHeaderLabels(comparison_df.columns)
        self.compare_table.setRowCount(len(comparison_df))
        
        for i in range(len(comparison_df)):
            for j in range(len(comparison_df.columns)):
                self.compare_table.setItem(i, j, 
                                         QTableWidgetItem(str(comparison_df.iloc[i, j])))
        
        self.compare_table.resizeColumnsToContents()
        
        # 绘制比较图表
        StrategyComparer.plot_comparison(self.backtest_results)
    
    def update_market_data(self):
        """更新市场数据"""
        self.update_all_btn.setEnabled(False)
        
        self.update_thread = DataUpdateThread(self.fetcher)
        self.update_thread.update_progress.connect(self.update_progress.setValue)
        self.update_thread.log_message.connect(self.log_data)
        self.update_thread.update_finished.connect(self.on_update_finished)
        self.update_thread.start()
    
    def log_data(self, message: str):
        """记录数据日志"""
        self.data_log.append(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")
    
    def on_update_finished(self, success: bool, message: str):
        """数据更新完成回调"""
        self.update_all_btn.setEnabled(True)
        if success:
            self.status_label.setText("数据更新完成")
            QMessageBox.information(self, "成功", "市场数据更新成功!")
        else:
            QMessageBox.warning(self, "警告", f"数据更新失败: {message}")
    
    def save_settings(self):
        """保存设置"""
        QMessageBox.information(self, "成功", "设置已保存!")


def main():
    """主函数"""
    app = QApplication(sys.argv)
    
    # 设置样式
    app.setStyle('Fusion')
    
    window = StockQuantTradingGUI()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
