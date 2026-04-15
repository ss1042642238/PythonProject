# 通用多网站财务分析爬虫

## 📖 简介

这是一款功能强大的通用多网站财务分析爬虫软件，专门为财务分析和经营决策而设计。支持灵活配置多个网站的数据抓取，包括财务指标、市场数据及经营信息等。

## ✨ 主要特性

### 🎯 核心功能
- ✅ **多网站支持**: 支持东方财富网、新浪财经、巨潮资讯等多个金融网站
- ✅ **灵活配置**: 自定义目标网站和抓取规则
- ✅ **图形界面**: 简洁易用的GUI界面，无需编程
- ✅ **多种数据类型**:
  - 财务数据（营业收入、净利润、总资产等）
  - 市场数据（股价、涨跌幅、成交量等）
  - 经营信息（公告、新闻等）

### 📊 数据导出
- **CSV格式**: Excel可直接打开
- **JSON格式**: 方便程序处理
- **Excel格式**: 包含格式，便于分析

### 🔧 技术特性
- 智能URL规则匹配
- 自动数据提取
- 请求延时控制
- 支持代理设置
- 进度实时显示
- 错误处理机制

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements_universal_crawler.txt
```

基础版本只需要：
```bash
pip install requests beautifulsoup4 lxml openpyxl
```

### 2. 运行程序

```bash
python 通用财务爬虫.py
```

### 3. 使用步骤

1. **输入目标URL**
   - 在左侧面板输入要抓取的网站URL
   - 每行一个URL
   - 或点击"加载示例URL"快速开始

2. **配置抓取选项**
   - 勾选"请求延时"避免被反爬
   - 设置并发数控制抓取速度
   - 选择要抓取的数据类型

3. **开始抓取**
   - 点击"开始抓取"按钮
   - 查看实时进度
   - 等待抓取完成

4. **查看结果**
   - 在右侧面板查看抓取结果
   - 双击记录查看详细数据

5. **导出数据**
   - 点击"导出CSV"保存为Excel可打开的文件
   - 点击"导出Excel"保存为Excel格式
   - 点击"导出JSON"保存为JSON格式

## 📝 配置说明

### 支持的网站

| 网站 | 数据类型 | 示例URL |
|------|----------|---------|
| 东方财富网 | 财务数据 | https://data.eastmoney.com/bbsj/000001.html |
| 新浪财经 | 市场数据 | https://finance.sina.com.cn/realstock/company/sh000001/nc.shtml |
| 巨潮资讯 | 经营信息 | http://www.cninfo.com.cn/new/disclosure/* |

### 自定义规则

程序支持自定义抓取规则，可以添加新的网站：

1. 点击"配置" → "管理抓取规则"
2. 点击"添加规则"
3. 填写规则信息：
   - 规则名称
   - URL模式（支持通配符*）
   - CSS选择器
   - 数据类型

## 📂 文件结构

```
.
├── 通用财务爬虫.py              # 主程序
├── requirements_universal_crawler.txt  # 依赖文件
├── README_通用财务爬虫.md        # 使用说明（本文件）
├── crawler_config.json          # 配置文件（自动生成）
└── weibo_data/                  # 数据保存目录（自动生成）
```

## 🔍 示例URL

### 财务数据
```
https://data.eastmoney.com/bbsj/000001.html  # 平安银行
https://data.eastmoney.com/bbsj/000002.html  # 万科A
https://data.eastmoney.com/bbsj/600000.html  # 浦发银行
```

### 市场数据
```
https://finance.sina.com.cn/realstock/company/sh000001/nc.shtml  # 上证指数
https://finance.sina.com.cn/realstock/company/sz000001/nc.shtml  # 平安银行
```

### 经营信息
```
http://www.cninfo.com.cn/new/disclosure/stock
```

## 💡 使用技巧

### 1. 批量抓取
- 在URL输入框中粘贴多个URL（每行一个）
- 程序会自动逐个抓取

### 2. 数据过滤
- 在抓取选项中选择特定的数据类型
- 只获取需要的财务数据、市场数据或经营信息

### 3. 避免被封
- 勾选"请求延时"选项
- 设置合理的并发数（建议3-5）
- 如有需要，使用代理IP

### 4. 数据分析
- 导出为Excel格式
- 使用Excel的数据透视表进行分析
- 或导出为JSON，用Python进行深度分析

## 🛠️ 高级功能

### 自定义规则
程序允许用户添加自定义规则来支持新网站：

```python
from 通用财务爬虫 import WebsiteRule, DataExtractor

# 创建自定义规则
custom_rule = WebsiteRule(
    name="我的网站",
    url_pattern="https://example.com/data/*",
    selectors={
        "price": ".price-value",
        "volume": ".volume-value",
    },
    data_type="market"
)

# 添加规则
extractor = DataExtractor()
extractor.rules.append(custom_rule)
```

### 编程接口
除了GUI，程序也提供编程接口：

```python
from 通用财务爬虫 import CrawlerEngine, DataExporter

# 创建爬虫引擎
crawler = CrawlerEngine()

# 抓取URL
urls = [
    "https://data.eastmoney.com/bbsj/000001.html",
    "https://data.eastmoney.com/bbsj/000002.html"
]

data = crawler.crawl_urls(urls)

# 导出数据
DataExporter.export_to_csv(data, "output.csv")
DataExporter.export_to_excel(data, "output.xlsx")
```

## ⚠️ 注意事项

### 法律合规
- 仅用于学习和研究目的
- 遵守目标网站的robots.txt协议
- 不要频繁请求，避免对服务器造成压力
- 尊重网站的使用条款

### 反爬机制
- 某些网站有反爬机制，可能需要设置延时
- 使用真实浏览器User-Agent
- 必要时使用代理IP

### 数据准确性
- 爬虫数据仅供参考
- 实际决策请以官方发布数据为准
- 建议与多个数据源对比验证

## 📞 常见问题

### Q1: 为什么抓取失败？
A: 可能原因：
- URL格式错误
- 网站有反爬机制
- 网络连接问题
- 未安装依赖库

### Q2: 如何添加新网站？
A: 需要编写自定义规则，参考"高级功能"部分

### Q3: 导出的Excel打不开？
A: 确保已安装openpyxl库：`pip install openpyxl`

### Q4: 如何提高抓取速度？
A: 可以适当增加并发数，但要注意不要太高以免被封

### Q5: 抓取的数据不完整？
A: 某些网站需要登录才能获取完整数据，需要额外处理

## 🔄 更新日志

### v1.0 (2024-03-15)
- ✅ 初始版本发布
- ✅ 支持多网站数据抓取
- ✅ 图形界面
- ✅ 多格式数据导出
- ✅ 灵活配置系统

## 📄 许可证

本项目仅供学习和研究使用。

## 🙏 致谢

感谢所有开源项目的贡献者！

---

**祝您使用愉快！如有问题，请随时反馈。**
