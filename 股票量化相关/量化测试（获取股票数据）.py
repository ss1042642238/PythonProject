import akshare as ak
import matplotlib.pyplot as plt
import pandas as pd

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False


def get_stock_data(stock_code, start_date, end_date):
    """获取A股股票数据"""
    try:
        # 获取数据
        df = ak.stock_zh_a_hist(
            symbol=stock_code,
            period="daily",
            start_date=start_date.replace('-', ''),
            end_date=end_date.replace('-', ''),
            adjust="qfq"
        )

        # 检查数据是否为空
        if df.empty:
            print("未获取到数据")
            return None

        # 重命名列（根据实际列数调整）
        if len(df.columns) == 12:
            df.columns = ['日期', '开盘', '收盘', '最高', '最低', '成交量',
                          '成交额', '振幅', '涨跌幅', '涨跌额', '换手率', '昨收']
        elif len(df.columns) == 11:
            df.columns = ['日期', '开盘', '收盘', '最高', '最低', '成交量',
                          '成交额', '振幅', '涨跌幅', '涨跌额', '换手率']

        # 转换日期格式
        df['日期'] = pd.to_datetime(df['日期'])
        df.set_index('日期', inplace=True)

        # 转换数据类型为数值型
        for col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

        return df

    except Exception as e:
        print(f"获取数据时出错：{e}")
        return None


# 主程序
if __name__ == "__main__":
    # 参数设置
    stock_code = "600519"  # 贵州茅台
    start_date = "2023-01-01"
    end_date = "2024-01-01"

    # 获取数据
    df = get_stock_data(stock_code, start_date, end_date)

    if df is not None:
        # 显示数据信息
        print(f"\n数据获取成功！")
        print(f"数据形状：{df.shape}")
        print(f"日期范围：{df.index[0].strftime('%Y-%m-%d')} 到 {df.index[-1].strftime('%Y-%m-%d')}")
        print(f"\n前5行数据：")
        print(df.head())

        # 基本统计信息
        print(f"\n基本统计信息：")
        print(df.describe())

        # 可视化
        fig, axes = plt.subplots(2, 1, figsize=(14, 10))

        # 股价走势
        axes[0].plot(df.index, df['收盘'], label='收盘价', color='blue', linewidth=1.5)
        axes[0].set_title(f'{stock_code} 收盘价走势', fontsize=14)
        axes[0].set_xlabel('日期')
        axes[0].set_ylabel('价格 (元)')
        axes[0].grid(True, alpha=0.3)
        axes[0].legend()

        # 成交量
        axes[1].bar(df.index, df['成交量'], color='gray', alpha=0.6)
        axes[1].set_title(f'{stock_code} 成交量', fontsize=14)
        axes[1].set_xlabel('日期')
        axes[1].set_ylabel('成交量')
        axes[1].grid(True, alpha=0.3)

        plt.tight_layout()
        plt.show()

        # 保存数据
        df.to_csv(f'{stock_code}_股票数据.csv', encoding='utf-8-sig')
        print(f"\n数据已保存到 {stock_code}_股票数据.csv")
    else:
        print("数据获取失败，请检查网络或参数")