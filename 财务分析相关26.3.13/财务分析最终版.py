"""
财务分析报告生成器 - 最终版
生成包含完整分析的文本报告
"""

import csv
from datetime import datetime


class FinancialReportGenerator:
    """财务报告生成器"""

    def __init__(self, data_path, company_name="财务分析对象"):
        self.data_path = data_path
        self.company_name = company_name
        self.headers = []
        self.data_rows = []
        self.result = None

    def load_data(self):
        """读取CSV数据"""
        try:
            with open(self.data_path, 'r', encoding='utf-8-sig') as f:
                reader = csv.reader(f)
                rows = list(reader)
                self.headers = rows[0] if rows else []
                self.data_rows = rows[1:] if len(rows) > 1 else []
            print(f"数据加载成功: {len(self.headers)}列, {len(self.data_rows)}行")
            return True
        except Exception as e:
            print(f"数据加载失败: {e}")
            return False

    def analyze(self):
        """分析数据"""
        periods = self.headers[1:]
        n_periods = len(periods)

        # 分类
        assets = []
        liabilities = []
        equities = []

        for row in self.data_rows:
            if len(row) < 2:
                continue
            subject = str(row[0])
            try:
                values = [float(v) if v and v.strip() else 0 for v in row[1:]]
            except:
                continue

            if '资产' in subject:
                assets.append({'subject': subject, 'values': values})
            elif '负债' in subject or '借款' in subject or '应付' in subject:
                liabilities.append({'subject': subject, 'values': values})
            elif '权益' in subject or '本' in subject:
                equities.append({'subject': subject, 'values': values})

        # 计算
        total_assets = [sum(item['values'][i] if i < len(item['values']) else 0
                          for item in assets) for i in range(n_periods)]
        total_liabilities = [sum(item['values'][i] if i < len(item['values']) else 0
                               for item in liabilities) for i in range(n_periods)]
        total_equity = [sum(item['values'][i] if i < len(item['values']) else 0
                           for item in equities) for i in range(n_periods)]

        debt_ratios = [(total_liabilities[i] / total_assets[i] * 100
                       if total_assets[i] != 0 else 0) for i in range(n_periods)]

        growth_rates = [0]
        for i in range(1, n_periods):
            if total_assets[i-1] != 0:
                growth_rates.append((total_assets[i] - total_assets[i-1]) / total_assets[i-1] * 100)
            else:
                growth_rates.append(0)

        self.result = {
            'periods': periods,
            'total_assets': total_assets,
            'total_liabilities': total_liabilities,
            'total_equity': total_equity,
            'debt_ratios': debt_ratios,
            'growth_rates': growth_rates,
            'assets': assets
        }
        print("数据分析完成")
        return True

    def generate_report(self, output_path=None):
        """生成报告"""
        if not self.result:
            print("请先分析数据")
            return False

        lines = []
        lines.append("="*80)
        lines.append(f"{self.company_name} - 财务分析报告".center(80))
        lines.append("="*80)
        lines.append(f"报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("="*80)
        lines.append("")

        # 1. 概述
        lines.append("【报告概述】")
        lines.append("-"*80)
        lines.append(f"本报告基于{self.company_name}的科目余额表数据进行综合财务分析。")
        lines.append("报告涵盖了资产负债情况、偿债能力、增长趋势等维度的分析。")
        lines.append("")

        # 2. 资产负债
        periods = self.result['periods']
        latest_idx = len(periods) - 1

        lines.append("【资产负债分析】")
        lines.append("-"*80)
        lines.append("关键指标:")
        lines.append(f"  - 最新总资产: {self.result['total_assets'][latest_idx]:,.2f}")
        lines.append(f"  - 最新总负债: {self.result['total_liabilities'][latest_idx]:,.2f}")
        lines.append(f"  - 最新所有者权益: {self.result['total_equity'][latest_idx]:,.2f}")
        lines.append("")

        lines.append("期间数据:")
        lines.append(f"{'期间':<15} {'总资产':>15} {'总负债':>15} {'资产负债率':>15}")
        lines.append("-"*80)
        for i, period in enumerate(periods):
            lines.append(f"{period:<15} "
                        f"{self.result['total_assets'][i]:>15,.2f} "
                        f"{self.result['total_liabilities'][i]:>15,.2f} "
                        f"{self.result['debt_ratios'][i]:>14.2f}%")
        lines.append("")

        # 3. 偿债能力
        lines.append("【偿债能力分析】")
        lines.append("-"*80)
        debt_ratio = self.result['debt_ratios'][latest_idx]
        lines.append(f"最新资产负债率: {debt_ratio:.2f}%")

        if debt_ratio < 40:
            assessment = "较低，偿债压力较小，财务风险较低"
        elif debt_ratio < 60:
            assessment = "适中，财务结构较为合理"
        else:
            assessment = "较高，偿债压力较大，需关注财务风险"

        lines.append(f"财务评估: {assessment}")
        lines.append("")

        # 4. 增长趋势
        lines.append("【增长趋势分析】")
        lines.append("-"*80)
        growth_rate = self.result['growth_rates'][-1] if len(self.result['growth_rates']) > 1 else 0
        lines.append(f"最新资产增长率: {growth_rate:.2f}%")

        if growth_rate > 20:
            growth_assessment = "增长强劲，处于快速扩张期"
        elif growth_rate > 10:
            growth_assessment = "增长良好，稳步发展"
        elif growth_rate > 0:
            growth_assessment = "小幅增长，发展平稳"
        else:
            growth_assessment = "增长放缓，需关注经营状况"

        lines.append(f"增长评估: {growth_assessment}")
        lines.append("")

        lines.append("增长率趋势:")
        for i, rate in enumerate(self.result['growth_rates'][1:], 1):
            lines.append(f"  {periods[i]}: {rate:.2f}%")
        lines.append("")

        # 5. 主要资产科目
        lines.append("【主要资产科目分布】")
        lines.append("-"*80)
        sorted_assets = sorted(self.result['assets'],
                               key=lambda x: abs(x['values'][latest_idx]) if latest_idx < len(x['values']) else 0,
                               reverse=True)[:10]
        for i, item in enumerate(sorted_assets, 1):
            value = item['values'][latest_idx] if latest_idx < len(item['values']) else 0
            if abs(value) > 0:
                lines.append(f"  {i}. {item['subject']}: {value:,.2f}")
        lines.append("")

        # 6. 综合评价
        lines.append("【综合评价与建议】")
        lines.append("-"*80)
        lines.append("财务状况评价:")
        for point in self._generate_evaluation():
            lines.append(f"  - {point}")
        lines.append("")

        lines.append("管理建议:")
        for i, suggestion in enumerate(self._generate_suggestions(), 1):
            lines.append(f"  {i}. {suggestion}")
        lines.append("")

        # 7. 结论
        lines.append("【结论】")
        lines.append("-"*80)
        for point in self._generate_conclusion():
            lines.append(f"  - {point}")
        lines.append("")

        lines.append("="*80)
        lines.append("报告结束".center(80))
        lines.append("="*80)

        # 输出
        report_text = "\n".join(lines)
        print("\n" + report_text)

        # 保存
        if output_path is None:
            output_path = f"{self.company_name}_财务分析报告_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_text)

        print(f"\n报告已保存: {output_path}")
        return True

    def _generate_evaluation(self):
        """生成评价"""
        evaluation = []
        latest_idx = -1

        assets = self.result['total_assets'][latest_idx]
        if assets > 1000000000:
            evaluation.append("资产规模庞大，资金实力雄厚")
        elif assets > 100000000:
            evaluation.append("资产规模较大，具备一定资金实力")
        else:
            evaluation.append("资产规模适中，处于发展阶段")

        debt_ratio = self.result['debt_ratios'][latest_idx]
        if debt_ratio < 40:
            evaluation.append("资产负债率较低，财务结构稳健")
        elif debt_ratio < 60:
            evaluation.append("资产负债率适中，财务风险可控")
        else:
            evaluation.append("资产负债率较高，建议优化资本结构")

        growth_rate = self.result['growth_rates'][-1] if len(self.result['growth_rates']) > 1 else 0
        if growth_rate > 15:
            evaluation.append("资产增长较快，发展势头良好")
        elif growth_rate > 5:
            evaluation.append("资产保持稳定增长")
        else:
            evaluation.append("资产增长放缓，需关注经营效率")

        return evaluation

    def _generate_suggestions(self):
        """生成建议"""
        suggestions = []
        latest_idx = -1

        debt_ratio = self.result['debt_ratios'][latest_idx]
        if debt_ratio > 60:
            suggestions.append("控制负债规模，优化债务结构")
        if debt_ratio > 40:
            suggestions.append("适当增加权益融资，改善资本结构")

        growth_rate = self.result['growth_rates'][-1] if len(self.result['growth_rates']) > 1 else 0
        if growth_rate < 5:
            suggestions.append("关注资产使用效率，提高周转率")
        if growth_rate > 20:
            suggestions.append("注意风险管控，保持稳健发展")

        suggestions.append("建立财务预警机制，监控关键指标")
        suggestions.append("加强成本管理，提高盈利能力")
        suggestions.append("优化资产结构，提高资产质量")

        return suggestions

    def _generate_conclusion(self):
        """生成结论"""
        conclusion = []
        debt_ratio = self.result['debt_ratios'][-1]
        growth_rate = self.result['growth_rates'][-1] if len(self.result['growth_rates']) > 1 else 0

        if debt_ratio < 50 and growth_rate > 10:
            conclusion.append("财务状况良好，资产健康增长，财务风险可控")
            conclusion.append("具备持续发展的基础")
        elif debt_ratio > 60:
            conclusion.append("负债水平较高，需重点关注偿债能力")
            conclusion.append("建议采取措施优化资本结构，降低财务风险")
        elif growth_rate < 5:
            conclusion.append("增长速度放缓，需关注经营效率")
            conclusion.append("建议加强成本管控，提升运营效率")
        else:
            conclusion.append("财务状况基本稳定，建议保持谨慎的财务政策")
            conclusion.append("同时寻求新的增长机会，提升综合竞争力")

        return conclusion

    def run(self, output_path=None):
        """运行完整流程"""
        print("="*80)
        print("财务分析报告生成器")
        print("="*80)

        if not self.load_data():
            return False

        if not self.analyze():
            return False

        if not self.generate_report(output_path):
            return False

        print("\n分析完成!")
        return True


def main():
    # 创建演示数据
    demo_csv = """科目名称,2023年,2024年
货币资金,500000,600000
应收账款,300000,350000
存货,200000,250000
固定资产,1000000,1200000
流动资产,1000000,1200000
非流动资产,1500000,1800000
总资产,2500000,3000000
短期借款,200000,250000
应付账款,300000,350000
流动负债,500000,600000
长期借款,300000,400000
总负债,800000,1000000
实收资本,500000,600000
未分配利润,1200000,1400000
所有者权益,1700000,2000000"""

    demo_path = r"d:\Users\10426\PycharmProjects\PythonProject\科目余额表_演示.csv"
    with open(demo_path, 'w', encoding='utf-8-sig') as f:
        f.write(demo_csv)

    print("演示数据已生成，您也可以使用实际的科目余额表CSV文件")
    print(f"演示文件: {demo_path}\n")

    analyzer = FinancialReportGenerator(demo_path, "演示公司")
    analyzer.run()


if __name__ == "__main__":
    main()
