"""
财务分析报告生成器 - 简化版
基于科目余额表生成包含图表的Word格式财务分析报告
不依赖pandas，使用xlrd读取Excel
"""

import xlrd
from datetime import datetime
import matplotlib.pyplot as plt
import warnings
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
    print("警告: python-docx 未安装")
    print("请运行: pip install python-docx")


class SimpleFinancialAnalyzer:
    """简化版财务分析器"""

    def __init__(self, data_path: str, company_name: str = "财务分析对象"):
        self.data_path = data_path
        self.company_name = company_name
        self.raw_data = None
        self.headers = []
        self.data_rows = []
        self.chart_images = {}

    def load_data(self):
        """加载Excel数据"""
        try:
            workbook = xlrd.open_workbook(self.data_path)
            sheet = workbook.sheet_by_index(0)

            # 读取表头
            self.headers = [sheet.cell_value(0, col) for col in range(sheet.ncols)]

            # 读取数据
            self.data_rows = []
            for row_idx in range(1, sheet.nrows):
                row_data = []
                for col_idx in range(sheet.ncols):
                    cell_value = sheet.cell_value(row_idx, col_idx)
                    try:
                        row_data.append(float(cell_value) if col_idx > 0 else str(cell_value))
                    except:
                        row_data.append(str(cell_value))
                self.data_rows.append(row_data)

            print(f"成功加载数据: {len(self.headers)} 列, {len(self.data_rows)} 行")
            print(f"表头: {self.headers}")
            print(f"\n前5行数据:")
            for row in self.data_rows[:5]:
                print(f"  {row}")
            return True
        except Exception as e:
            print(f"加载数据失败: {e}")
            return False

    def analyze_data(self):
        """分析财务数据"""
        if not self.data_rows:
            print("请先加载数据")
            return False

        # 提取数值数据（跳过第一列科目名称）
        periods = self.headers[1:]
        n_periods = len(periods)

        # 分类科目
        asset_items = []
        liability_items = []
        equity_items = []
        income_items = []

        for row in self.data_rows:
            subject = row[0] if isinstance(row[0], str) else str(row[0])
            values = row[1:] if len(row) > 1 else []

            subject_lower = subject.lower()

            if any(kw in subject for kw in ['资产', '资产']):
                asset_items.append({'subject': subject, 'values': values})
            elif any(kw in subject for kw in ['负债', '借款', '应付']):
                liability_items.append({'subject': subject, 'values': values})
            elif any(kw in subject for kw in ['权益', '本', '利润']):
                equity_items.append({'subject': subject, 'values': values})
            elif any(kw in subject for kw in ['收入', '收益', '费用', '成本']):
                income_items.append({'subject': subject, 'values': values})

        # 计算汇总
        total_assets = [sum(item['values'][i] if i < len(item['values']) else 0
                           for item in asset_items) for i in range(n_periods)]
        total_liabilities = [sum(item['values'][i] if i < len(item['values']) else 0
                                for item in liability_items) for i in range(n_periods)]
        total_equity = [sum(item['values'][i] if i < len(item['values']) else 0
                           for item in equity_items) for i in range(n_periods)]

        # 计算资产负债率
        debt_ratios = [(total_liabilities[i] / total_assets[i] * 100
                       if total_assets[i] != 0 else 0) for i in range(n_periods)]

        # 计算增长率
        growth_rates = [0]
        for i in range(1, n_periods):
            if total_assets[i-1] != 0:
                growth_rates.append((total_assets[i] - total_assets[i-1]) / total_assets[i-1] * 100)
            else:
                growth_rates.append(0)

        self.analysis_result = {
            'periods': periods,
            'total_assets': total_assets,
            'total_liabilities': total_liabilities,
            'total_equity': total_equity,
            'debt_ratios': debt_ratios,
            'growth_rates': growth_rates,
            'asset_items': asset_items,
            'liability_items': liability_items
        }

        print(f"\n分析完成:")
        print(f"  资产科目: {len(asset_items)} 个")
        print(f"  负债科目: {len(liability_items)} 个")
        print(f"  权益科目: {len(equity_items)} 个")
        print(f"  损益科目: {len(income_items)} 个")

        return True

    def generate_charts(self):
        """生成图表"""
        if not hasattr(self, 'analysis_result'):
            print("请先分析数据")
            return False

        periods = self.analysis_result['periods']

        # 图表1: 资产负债趋势图
        fig1, ax1 = plt.subplots(figsize=(12, 6))

        x = range(len(periods))
        width = 0.25

        ax1.bar([i - width for i in x], self.analysis_result['total_assets'],
                width, label='总资产', color='#4CAF50', alpha=0.8)
        ax1.bar(x, self.analysis_result['total_liabilities'],
                width, label='总负债', color='#FF5722', alpha=0.8)
        ax1.bar([i + width for i in x], self.analysis_result['total_equity'],
                width, label='所有者权益', color='#2196F3', alpha=0.8)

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

        debt_ratios = self.analysis_result['debt_ratios']
        colors = ['#FF5722' if x > 50 else '#4CAF50' for x in debt_ratios]

        ax2.bar(range(len(periods)), debt_ratios, color=colors, alpha=0.7)
        ax2.axhline(y=50, color='red', linestyle='--', linewidth=2, label='警戒线(50%)')

        ax2.set_xlabel('会计期间', fontsize=12)
        ax2.set_ylabel('资产负债率 (%)', fontsize=12)
        ax2.set_title('资产负债率变化趋势', fontsize=14, fontweight='bold')
        ax2.set_xticks(range(len(periods)))
        ax2.set_xticklabels(periods, rotation=45, ha='right')
        ax2.legend()
        ax2.grid(axis='y', alpha=0.3)

        for i, v in enumerate(debt_ratios):
            ax2.text(i, v + 1, f'{v:.1f}%', ha='center', va='bottom', fontsize=9)

        plt.tight_layout()
        self.chart_images['debt_ratio'] = self._save_chart_to_base64(fig2)
        plt.close()

        # 图表3: 主要资产科目分布（最新期间）
        fig3, ax3 = plt.subplots(figsize=(12, 8))

        asset_items = self.analysis_result['asset_items']
        latest_idx = len(periods) - 1

        # 获取最新期间的前15个资产科目
        asset_data = []
        asset_names = []
        for item in asset_items:
            if latest_idx < len(item['values']):
                value = item['values'][latest_idx]
                if abs(value) > 0:
                    asset_names.append(item['subject'])
                    asset_data.append(value)

        # 排序并取前15
        sorted_pairs = sorted(zip(asset_names, asset_data), key=lambda x: abs(x[1]), reverse=True)[:15]
        sorted_names = [x[0] for x in sorted_pairs]
        sorted_values = [x[1] for x in sorted_pairs]

        y_pos = range(len(sorted_names))
        colors = ['#4CAF50' if v >= 0 else '#FF5722' for v in sorted_values]

        ax3.barh(y_pos, sorted_values, color=colors, alpha=0.7)
        ax3.set_yticks(y_pos)
        ax3.set_yticklabels(sorted_names)
        ax3.set_xlabel('金额', fontsize=12)
        ax3.set_title(f'主要资产科目分布 - {periods[latest_idx]}', fontsize=14, fontweight='bold')
        ax3.grid(axis='x', alpha=0.3)

        for i, v in enumerate(sorted_values):
            ax3.text(v + (0.01 * max(abs(min(sorted_values)), abs(max(sorted_values))) if v >= 0 else -0.01 * max(abs(min(sorted_values)), abs(max(sorted_values)))),
                    i, f' {v:,.0f}', va='center', fontsize=8)

        plt.tight_layout()
        self.chart_images['distribution'] = self._save_chart_to_base64(fig3)
        plt.close()

        # 图表4: 资产增长率
        fig4, ax4 = plt.subplots(figsize=(10, 6))

        growth_rates = self.analysis_result['growth_rates'][1:]  # 跳过第一个

        ax4.plot(range(len(growth_rates)), growth_rates,
                marker='o', linewidth=2, markersize=8, color='#2196F3')
        ax4.axhline(y=0, color='gray', linestyle='-', linewidth=1)
        ax4.axhline(y=10, color='green', linestyle='--', alpha=0.5, label='10%增长线')

        ax4.set_xlabel('期间', fontsize=12)
        ax4.set_ylabel('资产增长率 (%)', fontsize=12)
        ax4.set_title('资产增长率趋势', fontsize=14, fontweight='bold')
        ax4.set_xticks(range(len(growth_rates)))
        ax4.set_xticklabels(periods[1:], rotation=45, ha='right')
        ax4.legend()
        ax4.grid(True, alpha=0.3)

        for i, v in enumerate(growth_rates):
            ax4.text(i, v + (2 if v >= 0 else -2), f'{v:.1f}%',
                    ha='center', va='bottom' if v >= 0 else 'top', fontsize=9)

        plt.tight_layout()
        self.chart_images['growth'] = self._save_chart_to_base64(fig4)
        plt.close()

        print("图表生成完成")
        return True

    def _save_chart_to_base64(self, fig):
        """保存图表为base64"""
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode()
        return img_base64

    def generate_word_report(self, output_path: str = None):
        """生成Word报告"""
        if not DOCX_AVAILABLE:
            print("python-docx未安装，无法生成Word报告")
            return False

        if not hasattr(self, 'analysis_result') or not self.chart_images:
            print("请先分析数据并生成图表")
            return False

        doc = Document()

        # 设置默认字体
        doc.styles['Normal'].font.name = '宋体'
        doc.styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

        # 标题
        title = doc.add_heading(self.company_name, level=0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        subtitle = doc.add_paragraph('财务分析报告')
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        subtitle.runs[0].font.size = Pt(14)
        subtitle.runs[0].font.color.rgb = RGBColor(100, 100, 100)

        # 生成时间
        time_para = doc.add_paragraph(f'报告生成时间: {datetime.now().strftime("%Y年%m月%d日 %H:%M")}')
        time_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        time_para.runs[0].font.size = Pt(10)

        doc.add_paragraph()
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

        if 'trend' in self.chart_images:
            doc.add_heading('资产负债趋势', level=2)
            self._add_image_to_doc(doc, self.chart_images['trend'], width=6)

        periods = self.analysis_result['periods']
        latest_idx = len(periods) - 1

        doc.add_paragraph('关键指标：')
        doc.add_paragraph(f'• 最新总资产: {self.analysis_result["total_assets"][latest_idx]:,.2f}')
        doc.add_paragraph(f'• 最新总负债: {self.analysis_result["total_liabilities"][latest_idx]:,.2f}')
        doc.add_paragraph(f'• 最新所有者权益: {self.analysis_result["total_equity"][latest_idx]:,.2f}')

        # 3. 偿债能力分析
        doc.add_page_break()
        doc.add_heading('三、偿债能力分析', level=1)

        if 'debt_ratio' in self.chart_images:
            self._add_image_to_doc(doc, self.chart_images['debt_ratio'], width=5)

        debt_ratio = self.analysis_result['debt_ratios'][latest_idx]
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
            self._add_image_to_doc(doc, self.chart_images['distribution'], width=6)

        # 5. 增长分析
        doc.add_page_break()
        doc.add_heading('五、增长趋势分析', level=1)

        if 'growth' in self.chart_images:
            self._add_image_to_doc(doc, self.chart_images['growth'], width=5)

        growth_rate = self.analysis_result['growth_rates'][-1] if len(self.analysis_result['growth_rates']) > 1 else 0
        doc.add_paragraph()
        doc.add_paragraph(f'最新资产增长率: {growth_rate:.2f}%')

        if growth_rate > 20:
            growth_assessment = "增长强劲，公司处于快速扩张期"
        elif growth_rate > 10:
            growth_assessment = "增长良好，公司稳步发展"
        elif growth_rate > 0:
            growth_assessment = "小幅增长，公司发展平稳"
        else:
            growth_assessment = "增长放缓，需关注经营状况"

        doc.add_paragraph(f'• 增长评估: {growth_assessment}')

        # 6. 综合评价
        doc.add_heading('六、综合评价与建议', level=1)

        doc.add_heading('6.1 财务状况评价', level=2)
        evaluation = self._generate_evaluation()
        for point in evaluation:
            doc.add_paragraph(f'• {point}')

        doc.add_heading('6.2 管理建议', level=2)
        suggestions = self._generate_suggestions()
        for i, suggestion in enumerate(suggestions, 1):
            doc.add_paragraph(f'{i}. {suggestion}')

        # 7. 数据表格
        doc.add_page_break()
        doc.add_heading('七、财务指标汇总', level=1)

        table = doc.add_table(rows=len(periods) + 1, cols=4)
        table.style = 'Light Grid Accent 1'

        header_cells = table.rows[0].cells
        header_cells[0].text = '期间'
        header_cells[1].text = '总资产'
        header_cells[2].text = '总负债'
        header_cells[3].text = '资产负债率(%)'

        for i, period in enumerate(periods):
            row = table.rows[i + 1].cells
            row[0].text = str(period)
            row[1].text = f'{self.analysis_result["total_assets"][i]:,.2f}'
            row[2].text = f'{self.analysis_result["total_liabilities"][i]:,.2f}'
            row[3].text = f'{self.analysis_result["debt_ratios"][i]:.2f}'

        # 保存文档
        if output_path is None:
            output_path = f"{self.company_name}_财务分析报告_{datetime.now().strftime('%Y%m%d_%H%M')}.docx"

        doc.save(output_path)
        print(f"\nWord报告已生成: {output_path}")
        return True

    def _add_image_to_doc(self, doc, img_base64, width=6):
        """添加图片到文档"""
        img_data = base64.b64decode(img_base64)
        img_stream = io.BytesIO(img_data)
        doc.add_picture(img_stream, width=Inches(width))

    def _generate_evaluation(self):
        """生成财务评价"""
        evaluation = []
        latest_idx = -1

        assets = self.analysis_result['total_assets'][latest_idx]
        if assets > 1000000000:
            evaluation.append("公司资产规模庞大，资金实力雄厚")
        elif assets > 100000000:
            evaluation.append("公司资产规模较大，具备一定资金实力")
        else:
            evaluation.append("公司资产规模适中，处于发展阶段")

        debt_ratio = self.analysis_result['debt_ratios'][latest_idx]
        if debt_ratio < 40:
            evaluation.append("资产负债率处于较低水平，财务结构稳健")
        elif debt_ratio < 60:
            evaluation.append("资产负债率适中，财务风险可控")
        else:
            evaluation.append("资产负债率较高，建议优化资本结构")

        growth_rate = self.analysis_result['growth_rates'][-1] if len(self.analysis_result['growth_rates']) > 1 else 0
        if growth_rate > 15:
            evaluation.append("资产增长较快，公司发展势头良好")
        elif growth_rate > 5:
            evaluation.append("资产保持稳定增长")
        else:
            evaluation.append("资产增长放缓，需关注经营效率")

        return evaluation

    def _generate_suggestions(self):
        """生成管理建议"""
        suggestions = []
        latest_idx = -1

        debt_ratio = self.analysis_result['debt_ratios'][latest_idx]

        if debt_ratio > 60:
            suggestions.append("建议控制负债规模，优化债务结构，降低财务风险")
        if debt_ratio > 40:
            suggestions.append("适当增加权益融资，改善资本结构")

        growth_rate = self.analysis_result['growth_rates'][-1] if len(self.analysis_result['growth_rates']) > 1 else 0
        if growth_rate < 5:
            suggestions.append("关注资产使用效率，提高资产周转率")
        if growth_rate > 20:
            suggestions.append("在保持增长的同时，注意风险管控")

        suggestions.append("建立完善的财务预警机制，定期监控关键财务指标")
        suggestions.append("加强成本管理，提高盈利能力")
        suggestions.append("优化资产结构，提高资产质量")

        return suggestions

    def run(self, output_path: str = None):
        """运行完整分析"""
        print("="*70)
        print("财务分析报告生成器")
        print("="*70)

        print("\n[步骤1/5] 加载数据...")
        if not self.load_data():
            return False

        print("\n[步骤2/5] 分析数据...")
        if not self.analyze_data():
            return False

        print("\n[步骤3/5] 生成图表...")
        if not self.generate_charts():
            return False

        print("\n[步骤4/5] 生成Word报告...")
        if not self.generate_word_report(output_path):
            return False

        print("\n"+"="*70)
        print("分析完成！")
        print("="*70)
        return True


def main():
    """主函数"""
    data_path = r"d:\Users\10426\PycharmProjects\PythonProject\科目余额表.xls"
    output_path = r"d:\Users\10426\PycharmProjects\PythonProject\财务分析报告_自动生成.docx"

    analyzer = SimpleFinancialAnalyzer(
        data_path=data_path,
        company_name="示例公司"
    )

    analyzer.run(output_path)


if __name__ == "__main__":
    main()
