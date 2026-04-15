"""
财务分析报告生成器 - 纯文本版
基于科目余额表生成财务分析报告（纯文本格式）
"""

import csv
from datetime import datetime


class TextFinancialAnalyzer:
    """文本版财务分析器"""

    def __init__(self, data_path: str, company_name: str = "财务分析对象"):
        self.data_path = data_path
        self.company_name = company_name
        self.headers = []
        self.data_rows = []

    def load_data(self):
        """读取CSV文件（假设Excel已转换为CSV或使用纯文本）"""
        try:
            with open(self.data_path, 'r', encoding='utf-8-sig') as f:
                reader = csv.reader(f)
                rows = list(reader)

                self.headers = rows[0] if rows else []
                self.data_rows = rows[1:] if len(rows) > 1 else []

            print(f"成功加载数据: {len(self.headers)} 列, {len(self.data_rows)} 行")
            print(f"表头: {self.headers}")
            return True
        except Exception as e:
            print(f"加载数据失败: {e}")
            print(f"\n提示: 请先将Excel文件另存为CSV格式")
            return False

    def analyze_data(self):
        """分析数据"""
        if not self.data_rows:
            print("请先加载数据")
            return False

        periods = self.headers[1:]
        n_periods = len(periods)

        # 分类科目
        asset_items = []
        liability_items = []
        equity_items = []

        for row in self.data_rows:
            if len(row) < 2:
                continue

            subject = str(row[0])

            try:
                values = [float(v) if v and v.strip() else 0 for v in row[1:]]
            except:
                continue

            if any(kw in subject for kw in ['资产']):
                asset_items.append({'subject': subject, 'values': values})
            elif any(kw in subject for kw in ['负债', '借款', '应付']):
                liability_items.append({'subject': subject, 'values': values})
            elif any(kw in subject for kw in ['权益', '本', '利润']):
                equity_items.append({'subject': subject, 'values': values})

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

        return True

    def generate_report(self, output_path: str = None):
        """生成文本报告"""
        if not hasattr(self, 'analysis_result'):
            print("请先分析数据")
            return False

        report = []
        report.append("="*80)
        report.append(f"{self.company_name} - 财务分析报告".center(80))
        report.append("="*80)
        report.append(f"报告生成时间: {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}".center(80))
        report.append("="*80)
        report.append("")

        # 1. 报告概述
        report.append("一、报告概述")
        report.append("-"*80)
        report.append(f"本报告基于{self.company_name}的科目余额表数据进行综合财务分析。")
        report.append("报告涵盖了资产负债情况、偿债能力、增长趋势等多个维度的分析，")
        report.append("为决策提供数据支撑。")
        report.append("")

        # 2. 资产负债分析
        report.append("二、资产负债分析")
        report.append("-"*80)
        report.append("")

        periods = self.analysis_result['periods']
        latest_idx = len(periods) - 1

        report.append("关键指标:")
        report.append(f"  - 最新总资产: {self.analysis_result['total_assets'][latest_idx]:,.2f}")
        report.append(f"  - 最新总负债: {self.analysis_result['total_liabilities'][latest_idx]:,.2f}")
        report.append(f"  - 最新所有者权益: {self.analysis_result['total_equity'][latest_idx]:,.2f}")
        report.append("")

        report.append("期间数据:")
        report.append(f"{'期间':<20} {'总资产':>15} {'总负债':>15} {'资产负债率':>15}")
        report.append("-"*80)
        for i, period in enumerate(periods):
            report.append(f"{period:<20} "
                         f"{self.analysis_result['total_assets'][i]:>15,.2f} "
                         f"{self.analysis_result['total_liabilities'][i]:>15,.2f} "
                         f"{self.analysis_result['debt_ratios'][i]:>14.2f}%")
        report.append("")

        # 3. 偿债能力分析
        report.append("三、偿债能力分析")
        report.append("-"*80)
        report.append("")

        debt_ratio = self.analysis_result['debt_ratios'][latest_idx]
        report.append(f"最新资产负债率: {debt_ratio:.2f}%")

        if debt_ratio < 40:
            assessment = "较低，公司偿债压力较小，财务风险较低"
        elif debt_ratio < 60:
            assessment = "适中，公司财务结构较为合理"
        else:
            assessment = "较高，公司偿债压力较大，需关注财务风险"

        report.append(f"财务评估: {assessment}")
        report.append("")

        # 资产负债率趋势
        report.append("资产负债率趋势:")
        for i, ratio in enumerate(self.analysis_result['debt_ratios']):
            trend = "↑" if i > 0 and ratio > self.analysis_result['debt_ratios'][i-1] else ""
            trend = trend if trend else ("↓" if i > 0 and ratio < self.analysis_result['debt_ratios'][i-1] else "")
            report.append(f"  {periods[i]}: {ratio:.2f}% {trend}")
        report.append("")

        # 4. 增长趋势分析
        report.append("四、增长趋势分析")
        report.append("-"*80)
        report.append("")

        growth_rate = self.analysis_result['growth_rates'][-1] if len(self.analysis_result['growth_rates']) > 1 else 0
        report.append(f"最新资产增长率: {growth_rate:.2f}%")

        if growth_rate > 20:
            growth_assessment = "增长强劲，公司处于快速扩张期"
        elif growth_rate > 10:
            growth_assessment = "增长良好，公司稳步发展"
        elif growth_rate > 0:
            growth_assessment = "小幅增长，公司发展平稳"
        else:
            growth_assessment = "增长放缓，需关注经营状况"

        report.append(f"增长评估: {growth_assessment}")
        report.append("")

        report.append("增长率趋势:")
        for i, rate in enumerate(self.analysis_result['growth_rates'][1:], 1):
            report.append(f"  {periods[i]}: {rate:.2f}%")
        report.append("")

        # 5. 科目分布
        report.append("五、主要科目分布")
        report.append("-"*80)
        report.append("")

        report.append(f"主要资产科目 (共{len(self.analysis_result['asset_items'])}个):")
        asset_items = sorted(self.analysis_result['asset_items'],
                           key=lambda x: abs(x['values'][latest_idx]) if latest_idx < len(x['values']) else 0,
                           reverse=True)[:10]
        for i, item in enumerate(asset_items, 1):
            value = item['values'][latest_idx] if latest_idx < len(item['values']) else 0
            if abs(value) > 0:
                report.append(f"  {i}. {item['subject']}: {value:,.2f}")
        report.append("")

        # 6. 综合评价
        report.append("六、综合评价与建议")
        report.append("-"*80)
        report.append("")

        report.append("6.1 财务状况评价")
        evaluation = self._generate_evaluation()
        for point in evaluation:
            report.append(f"  • {point}")
        report.append("")

        report.append("6.2 管理建议")
        suggestions = self._generate_suggestions()
        for i, suggestion in enumerate(suggestions, 1):
            report.append(f"  {i}. {suggestion}")
        report.append("")

        # 7. 结论
        report.append("七、结论")
        report.append("-"*80)
        report.append("")

        conclusion = self._generate_conclusion()
        for point in conclusion:
            report.append(f"  {point}")
        report.append("")

        report.append("="*80)
        report.append("报告结束".center(80))
        report.append("="*80)

        # 输出报告
        report_text = "\n".join(report)
        print("\n" + report_text)

        # 保存到文件
        if output_path is None:
            output_path = f"{self.company_name}_财务分析报告_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_text)

        print(f"\n报告已保存至: {output_path}")
        return True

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

    def _generate_conclusion(self):
        """生成结论"""
        conclusion = []

        debt_ratio = self.analysis_result['debt_ratios'][-1]
        growth_rate = self.analysis_result['growth_rates'][-1] if len(self.analysis_result['growth_rates']) > 1 else 0

        if debt_ratio < 50 and growth_rate > 10:
            conclusion.append("总体而言，公司财务状况良好，资产保持健康增长，")
            conclusion.append("财务风险可控，具备持续发展的基础。")
        elif debt_ratio > 60:
            conclusion.append("公司当前负债水平较高，需重点关注偿债能力，")
            conclusion.append("建议采取措施优化资本结构，降低财务风险。")
        elif growth_rate < 5:
            conclusion.append("公司增长速度放缓，需关注经营效率和盈利能力，")
            conclusion.append("建议加强成本管控，提升运营效率。")
        else:
            conclusion.append("公司财务状况基本稳定，建议继续保持谨慎的财务政策，")
            conclusion.append("同时寻求新的增长机会，提升综合竞争力。")

        return conclusion

    def run(self, output_path: str = None):
        """运行完整分析"""
        print("="*80)
        print("财务分析报告生成器")
        print("="*80)

        print("\n[步骤1/3] 加载数据...")
        if not self.load_data():
            print("\n提示: 请先将Excel文件另存为CSV格式后再运行")
            return False

        print("\n[步骤2/3] 分析数据...")
        if not self.analyze_data():
            return False

        print("\n[步骤3/3] 生成报告...")
        if not self.generate_report(output_path):
            return False

        print("\n"+"="*80)
        print("分析完成！")
        print("="*80)
        return True


def main():
    """主函数"""
    # 演示数据
    demo_data = """科目名称,2023年,2024年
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

    # 保存演示数据
    demo_path = r"d:\Users\10426\PycharmProjects\PythonProject\科目余额表_演示.csv"
    with open(demo_path, 'w', encoding='utf-8-sig') as f:
        f.write(demo_data)

    print("已生成演示数据文件，您也可以替换为实际的科目余额表CSV文件")
    print(f"演示文件路径: {demo_path}\n")

    # 使用演示数据运行分析
    analyzer = TextFinancialAnalyzer(
        data_path=demo_path,
        company_name="演示公司"
    )

    analyzer.run()


if __name__ == "__main__":
    main()
