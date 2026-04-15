"""
财务分析报告生成器
基于科目余额表生成包含图表的Word格式财务分析报告
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import warnings
from datetime import datetime
import io
import base64

# 设置中文显示和警告过滤
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False
warnings.filterwarnings('ignore')

try:
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    print("警告: python-docx 未安装，Word报告功能不可用")
    print("请运行: pip install python-docx")


class FinancialReportGenerator:
    """财务分析报告生成器"""

    def __init__(self, data_path: str, company_name: str = "财务分析对象"):
        """
        初始化报告生成器

        Args:
            data_path: 科目余额表文件路径
            company_name: 公司名称
        """
        self.data_path = data_path
        self.company_name = company_name
        self.raw_data = None
        self.processed_data = {}
        self.indicators = {}
        self.chart_images = {}

    def load_data(self):
        """加载科目余额表数据"""
        try:
            self.raw_data = pd.read_excel(self.data_path)
            print(f"成功加载数据，共 {len(self.raw_data)} 行 {len(self.raw_data.columns)} 列")
            print(f"列名: {list(self.raw_data.columns)}")
            print(f"\n数据预览:\n{self.raw_data.head()}")
            return True
        except Exception as e:
            print(f"加载数据失败: {e}")
            return False

    def process_data(self):
        """处理和分类财务数据"""
        if self.raw_data is None:
            print("请先加载数据")
            return False

        df = self.raw_data.copy()

        # 尝试识别科目和数值列
        # 假设第一列为科目名称，其余列为各期数值
        subject_col = df.columns[0]
        periods = df.columns[1:]

        # 设置科目为索引
        df.set_index(subject_col, inplace=True)

        # 转换为数值类型
        df = df.apply(pd.to_numeric, errors='coerce')

        # 分类整理数据
        self.processed_data = {
            'subjects': list(df.index),
            'periods': list(periods),
            'balance_sheet': df,  # 科目余额表
            'summary': self._generate_summary(df)
        }

        print(f"\n数据处理完成，识别到 {len(self.processed_data['subjects'])} 个科目")
        return True

    def _generate_summary(self, df):
        """生成数据摘要"""
        summary = {
            'total_assets': df.sum(),
            'max_item': df.max(),
            'min_item': df.min(),
            'period_trend': df.pct_change(axis=1).mean()
        }
        return summary

    def calculate_indicators(self):
        """计算财务指标"""
        df = self.processed_data.get('balance_sheet')
        if df is None:
            print("请先处理数据")
            return False

        periods = self.processed_data['periods']

        # 1. 资产类指标
        asset_keywords = ['资产', '货币资金', '存货', '应收', '固定资产']
        assets = df.filter(regex='|'.join(asset_keywords), axis=0)

        # 2. 负债类指标
        liability_keywords = ['负债', '借款', '应付']
        liabilities = df.filter(regex='|'.join(liability_keywords), axis=0)

        # 3. 权益类指标
        equity_keywords = ['权益', '本', '利润']
        equities = df.filter(regex='|'.join(equity_keywords), axis=0)

        # 4. 损益类指标
        income_keywords = ['收入', '收益', '利润', '费用', '成本']
        incomes = df.filter(regex='|'.join(income_keywords), axis=0)

        # 计算指标
        indicators = {
            'asset_analysis': {
                'total_assets': assets.sum() if not assets.empty else pd.Series([0]*len(periods)),
                'asset_growth': assets.sum().pct_change() if not assets.empty else pd.Series([0]*len(periods))
            },
            'liability_analysis': {
                'total_liabilities': liabilities.sum() if not liabilities.empty else pd.Series([0]*len(periods)),
                'debt_ratio': (liabilities.sum() / assets.sum() * 100) if not assets.empty and not liabilities.empty else pd.Series([0]*len(periods))
            },
            'equity_analysis': {
                'total_equity': equities.sum() if not equities.empty else pd.Series([0]*len(periods))
            },
            'income_analysis': {
                'total_income': incomes.sum() if not incomes.empty else pd.Series([0]*len(periods))
            }
        }

        self.indicators = indicators
        print("财务指标计算完成")
        return True

    def generate_charts(self):
        """生成分析图表"""
        if not self.indicators:
            print("请先计算财务指标")
            return False

        periods = self.processed_data['periods']

        # 图表1: 资产负债趋势图
        fig1, ax1 = plt.subplots(figsize=(12, 6))

        assets = self.indicators['asset_analysis']['total_assets']
        liabilities = self.indicators['liability_analysis']['total_liabilities']
        equities = self.indicators['equity_analysis']['total_equity']

        x = range(len(periods))
        width = 0.25

        ax1.bar([i - width for i in x], assets.values, width, label='总资产', color='#4CAF50', alpha=0.8)
        ax1.bar(x, liabilities.values, width, label='总负债', color='#FF5722', alpha=0.8)
        ax1.bar([i + width for i in x], equities.values, width, label='所有者权益', color='#2196F3', alpha=0.8)

        ax1.set_xlabel('会计期间', fontsize=12)
        ax1.set_ylabel('金额', fontsize=12)
        ax1.set_title('资产负债趋势分析', fontsize=14, fontweight='bold')
        ax1.set_xticks(x)
        ax1.set_xticklabels(periods, rotation=45, ha='right')
        ax1.legend()
        ax1.grid(axis='y', alpha=0.3)

        plt.tight_layout()
        self.chart_images['trend'] = self._save_chart_to_base64(fig1)
        plt.close()

        # 图表2: 资产负债率变化
        fig2, ax2 = plt.subplots(figsize=(10, 6))

        debt_ratio = self.indicators['liability_analysis']['debt_ratio']
        colors = ['#FF5722' if x > 50 else '#4CAF50' for x in debt_ratio.values]

        ax2.bar(range(len(periods)), debt_ratio.values, color=colors, alpha=0.7)
        ax2.axhline(y=50, color='red', linestyle='--', linewidth=2, label='警戒线(50%)')

        ax2.set_xlabel('会计期间', fontsize=12)
        ax2.set_ylabel('资产负债率 (%)', fontsize=12)
        ax2.set_title('资产负债率变化趋势', fontsize=14, fontweight='bold')
        ax2.set_xticks(range(len(periods)))
        ax2.set_xticklabels(periods, rotation=45, ha='right')
        ax2.legend()
        ax2.grid(axis='y', alpha=0.3)

        # 添加数值标签
        for i, v in enumerate(debt_ratio.values):
            ax2.text(i, v + 1, f'{v:.1f}%', ha='center', va='bottom', fontsize=9)

        plt.tight_layout()
        self.chart_images['debt_ratio'] = self._save_chart_to_base64(fig2)
        plt.close()

        # 图表3: 科目余额分布（最新期间）
        fig3, ax3 = plt.subplots(figsize=(14, 8))

        df = self.processed_data['balance_sheet']
        latest_period = self.processed_data['periods'][-1]

        # 获取最新期间的科目余额（取前20个）
        latest_data = df[latest_period].sort_values(ascending=False).head(20)

        colors_pos = plt.cm.RdYlGn(latest_data[latest_data >= 0] / latest_data.max())
        colors_neg = plt.cm.Reds(abs(latest_data[latest_data < 0] / latest_data.min()))

        latest_data.plot(kind='barh', ax=ax3, color='#4CAF50', alpha=0.7)

        ax3.set_xlabel('余额', fontsize=12)
        ax3.set_ylabel('科目', fontsize=12)
        ax3.set_title(f'科目余额分布 - {latest_period}', fontsize=14, fontweight='bold')
        ax3.grid(axis='x', alpha=0.3)

        # 添加数值标签
        for i, v in enumerate(latest_data.values):
            ax3.text(v, i, f' {v:,.0f}', va='center', fontsize=8)

        plt.tight_layout()
        self.chart_images['distribution'] = self._save_chart_to_base64(fig3)
        plt.close()

        # 图表4: 资产增长率
        fig4, ax4 = plt.subplots(figsize=(10, 6))

        asset_growth = self.indicators['asset_analysis']['asset_growth'].iloc[1:] * 100

        ax4.plot(range(len(asset_growth)), asset_growth.values,
                marker='o', linewidth=2, markersize=8, color='#2196F3')
        ax4.axhline(y=0, color='gray', linestyle='-', linewidth=1)
        ax4.axhline(y=10, color='green', linestyle='--', alpha=0.5, label='10%增长线')

        ax4.set_xlabel('期间', fontsize=12)
        ax4.set_ylabel('资产增长率 (%)', fontsize=12)
        ax4.set_title('资产增长率趋势', fontsize=14, fontweight='bold')
        ax4.set_xticks(range(len(asset_growth)))
        ax4.set_xticklabels(periods[1:], rotation=45, ha='right')
        ax4.legend()
        ax4.grid(True, alpha=0.3)

        # 添加数值标签
        for i, v in enumerate(asset_growth.values):
            ax4.text(i, v + (1 if v >= 0 else -2), f'{v:.1f}%',
                    ha='center', va='bottom' if v >= 0 else 'top', fontsize=9)

        plt.tight_layout()
        self.chart_images['growth'] = self._save_chart_to_base64(fig4)
        plt.close()

        print("图表生成完成")
        return True

    def _save_chart_to_base64(self, fig):
        """将图表保存为base64编码"""
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode()
        return img_base64

    def generate_word_report(self, output_path: str = None):
        """生成Word格式报告"""
        if not DOCX_AVAILABLE:
            print("python-docx未安装，无法生成Word报告")
            return False

        if not self.indicators or not self.chart_images:
            print("请先生成指标和图表")
            return False

        # 创建Word文档
        doc = Document()

        # 设置默认字体
        doc.styles['Normal'].font.name = '宋体'
        doc.styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

        # 添加标题
        title = doc.add_heading(self.company_name, level=0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        subtitle = doc.add_paragraph('财务分析报告')
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        subtitle.runs[0].font.size = Pt(14)
        subtitle.runs[0].font.color.rgb = RGBColor(100, 100, 100)

        # 添加生成时间
        time_para = doc.add_paragraph(f'报告生成时间: {datetime.now().strftime("%Y年%m月%d日 %H:%M")}')
        time_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        time_para.runs[0].font.size = Pt(10)

        doc.add_paragraph()
        doc.add_paragraph()

        # 添加分隔线
        doc.add_paragraph('_' * 70)
        doc.add_paragraph()

        # 1. 报告概述
        doc.add_heading('一、报告概述', level=1)
        doc.add_paragraph(f"""
本报告基于{self.company_name}的科目余额表数据进行综合财务分析。
报告涵盖了资产负债情况、偿债能力、盈利能力等多个维度的分析，
并辅以可视化图表，为决策提供数据支撑。
        """.strip())

        # 2. 资产负债分析
        doc.add_heading('二、资产负债分析', level=1)

        # 插入趋势图
        if 'trend' in self.chart_images:
            doc.add_heading('资产负债趋势', level=2)
            self._add_image_to_doc(doc, self.chart_images['trend'], width=6)

        # 添加分析文本
        assets = self.indicators['asset_analysis']['total_assets']
        liabilities = self.indicators['liability_analysis']['total_liabilities']
        equities = self.indicators['equity_analysis']['total_equity']

        latest_idx = -1
        doc.add_paragraph('关键指标：')
        doc.add_paragraph(f'• 最新总资产: {assets.iloc[latest_idx]:,.2f}')
        doc.add_paragraph(f'• 最新总负债: {liabilities.iloc[latest_idx]:,.2f}')
        doc.add_paragraph(f'• 最新所有者权益: {equities.iloc[latest_idx]:,.2f}')

        # 3. 偿债能力分析
        doc.add_page_break()
        doc.add_heading('三、偿债能力分析', level=1)

        # 插入资产负债率图
        if 'debt_ratio' in self.chart_images:
            self._add_image_to_doc(doc, self.chart_images['debt_ratio'], width=5)

        debt_ratio = self.indicators['liability_analysis']['debt_ratio'].iloc[latest_idx]
        doc.add_paragraph()
        doc.add_paragraph(f'最新资产负债率: {debt_ratio:.2f}%')

        if debt_ratio < 40:
            assessment = "较低，公司偿债压力较小，财务风险较低"
        elif debt_ratio < 60:
            assessment = "适中，公司财务结构较为合理"
        else:
            assessment = "较高，公司偿债压力较大，需关注财务风险"

        doc.add_paragraph(f'• 财务评估: {assessment}')

        # 4. 科目分布分析
        doc.add_heading('四、科目余额分布分析', level=1)

        if 'distribution' in self.chart_images:
            self._add_image_to_doc(doc, self.chart_images['distribution'], width=7)

        df = self.processed_data['balance_sheet']
        latest_period = self.processed_data['periods'][-1]
        top_items = df[latest_period].sort_values(ascending=False).head(10)

        doc.add_paragraph(f'{latest_period} 主要科目余额 TOP 10:')
        for i, (subject, value) in enumerate(top_items.items(), 1):
            doc.add_paragraph(f'{i}. {subject}: {value:,.2f}')

        # 5. 增长分析
        doc.add_page_break()
        doc.add_heading('五、增长趋势分析', level=1)

        if 'growth' in self.chart_images:
            self._add_image_to_doc(doc, self.chart_images['growth'], width=5)

        asset_growth = self.indicators['asset_analysis']['asset_growth'].iloc[-1] * 100
        doc.add_paragraph()
        doc.add_paragraph(f'最新资产增长率: {asset_growth:.2f}%')

        if asset_growth > 20:
            growth_assessment = "增长强劲，公司处于快速扩张期"
        elif asset_growth > 10:
            growth_assessment = "增长良好，公司稳步发展"
        elif asset_growth > 0:
            growth_assessment = "小幅增长，公司发展平稳"
        else:
            growth_assessment = "增长放缓，需关注经营状况"

        doc.add_paragraph(f'• 增长评估: {growth_assessment}')

        # 6. 综合评价与建议
        doc.add_heading('六、综合评价与建议', level=1)

        doc.add_heading('6.1 财务状况评价', level=2)
        evaluation = self._generate_evaluation()
        for point in evaluation:
            doc.add_paragraph(f'• {point}')

        doc.add_heading('6.2 管理建议', level=2)
        suggestions = self._generate_suggestions()
        for i, suggestion in enumerate(suggestions, 1):
            doc.add_paragraph(f'{i}. {suggestion}')

        # 7. 附录
        doc.add_page_break()
        doc.add_heading('七、附录', level=1)
        doc.add_heading('财务指标汇总表', level=2)

        # 创建表格
        periods = self.processed_data['periods']
        table = doc.add_table(rows=len(periods) + 1, cols=4)
        table.style = 'Light Grid Accent 1'

        # 表头
        header_cells = table.rows[0].cells
        header_cells[0].text = '期间'
        header_cells[1].text = '总资产'
        header_cells[2].text = '总负债'
        header_cells[3].text = '资产负债率(%)'

        # 填充数据
        for i, period in enumerate(periods):
            row = table.rows[i + 1].cells
            row[0].text = str(period)
            row[1].text = f'{assets.iloc[i]:,.2f}'
            row[2].text = f'{liabilities.iloc[i]:,.2f}'
            row[3].text = f'{self.indicators["liability_analysis"]["debt_ratio"].iloc[i]:.2f}'

        # 保存文档
        if output_path is None:
            output_path = f"{self.company_name}_财务分析报告_{datetime.now().strftime('%Y%m%d')}.docx"

        doc.save(output_path)
        print(f"\nWord报告已生成: {output_path}")
        return True

    def _add_image_to_doc(self, doc, img_base64, width=6):
        """添加base64图片到Word文档"""
        img_data = base64.b64decode(img_base64)
        img_stream = io.BytesIO(img_data)
        doc.add_picture(img_stream, width=Inches(width))

    def _generate_evaluation(self):
        """生成财务评价"""
        evaluation = []

        # 资产规模评价
        assets = self.indicators['asset_analysis']['total_assets'].iloc[-1]
        if assets > 1000000000:
            evaluation.append("公司资产规模庞大，资金实力雄厚")
        elif assets > 100000000:
            evaluation.append("公司资产规模较大，具备一定资金实力")
        else:
            evaluation.append("公司资产规模适中，处于发展阶段")

        # 偿债能力评价
        debt_ratio = self.indicators['liability_analysis']['debt_ratio'].iloc[-1]
        if debt_ratio < 40:
            evaluation.append("资产负债率处于较低水平，财务结构稳健")
        elif debt_ratio < 60:
            evaluation.append("资产负债率适中，财务风险可控")
        else:
            evaluation.append("资产负债率较高，建议优化资本结构")

        # 增长能力评价
        growth = self.indicators['asset_analysis']['asset_growth'].iloc[-1] * 100
        if growth > 15:
            evaluation.append("资产增长较快，公司发展势头良好")
        elif growth > 5:
            evaluation.append("资产保持稳定增长")
        else:
            evaluation.append("资产增长放缓，需关注经营效率")

        return evaluation

    def _generate_suggestions(self):
        """生成管理建议"""
        suggestions = []

        debt_ratio = self.indicators['liability_analysis']['debt_ratio'].iloc[-1]

        if debt_ratio > 60:
            suggestions.append("建议控制负债规模，优化债务结构，降低财务风险")
        if debt_ratio > 40:
            suggestions.append("适当增加权益融资，改善资本结构")

        growth = self.indicators['asset_analysis']['asset_growth'].iloc[-1] * 100
        if growth < 5:
            suggestions.append("关注资产使用效率，提高资产周转率")
        if growth > 20:
            suggestions.append("在保持增长的同时，注意风险管控")

        suggestions.append("建立完善的财务预警机制，定期监控关键财务指标")
        suggestions.append("加强成本管理，提高盈利能力")
        suggestions.append("优化资产结构，提高资产质量")

        return suggestions

    def run_full_analysis(self, output_path: str = None):
        """运行完整分析流程"""
        print("="*70)
        print("财务分析报告生成器")
        print("="*70)

        print("\n[步骤1/5] 加载数据...")
        if not self.load_data():
            return False

        print("\n[步骤2/5] 处理数据...")
        if not self.process_data():
            return False

        print("\n[步骤3/5] 计算指标...")
        if not self.calculate_indicators():
            return False

        print("\n[步骤4/5] 生成图表...")
        if not self.generate_charts():
            return False

        print("\n[步骤5/5] 生成Word报告...")
        if not self.generate_word_report(output_path):
            return False

        print("\n"+"="*70)
        print("分析完成！")
        print("="*70)
        return True


def main():
    """主函数"""
    # 使用科目余额表
    data_path = r"d:\Users\10426\PycharmProjects\PythonProject\科目余额表.xls"
    output_path = r"d:\Users\10426\PycharmProjects\PythonProject\财务分析报告_自动生成.docx"

    # 创建报告生成器
    generator = FinancialReportGenerator(
        data_path=data_path,
        company_name="示例公司"
    )

    # 运行完整分析
    generator.run_full_analysis(output_path)


if __name__ == "__main__":
    main()
