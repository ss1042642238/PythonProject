# 微博爬虫使用文档

## 目录

1. [项目简介](#项目简介)
2. [功能特性](#功能特性)
3. [文件说明](#文件说明)
4. [快速开始](#快速开始)
5. [详细使用教程](#详细使用教程)
6. [API文档](#api文档)
7. [常见问题](#常见问题)
8. [注意事项](#注意事项)

---

## 项目简介

这是一个功能完整、结构清晰的微博爬虫程序，能够抓取微博的各类信息，包括文本内容、发布时间、用户信息、点赞数、评论数、转发数等关键数据。程序内置了反爬机制，支持数据导出为CSV和JSON格式。

### 主要特点

- ✅ 完整的数据抓取：文本、时间、用户信息、互动数据
- ✅ 反爬机制：随机延时、请求重试、模拟浏览器
- ✅ 灵活的数据存储：CSV/JSON格式
- ✅ 错误处理：完善的异常处理和重试机制
- ✅ 代码清晰：详细注释，易于扩展
- ✅ 多种使用方式：基础版、高级版、配置文件

---

## 功能特性

### 1. 数据抓取
- **文本内容**：微博正文（去除HTML标签）
- **发布时间**：微博发布的时间戳
- **用户信息**：用户ID、昵称、头像、粉丝数、关注数、微博数、认证状态
- **互动数据**：点赞数、评论数、转发数
- **附加信息**：来源、地理位置、图片数量、是否转发等

### 2. 反爬机制
- **随机延时**：每次请求间隔随机时间，避免固定模式
- **请求重试**：失败自动重试，可配置重试次数
- **模拟浏览器**：使用真实浏览器User-Agent
- **Cookie验证**：支持用户Cookie，提高成功率

### 3. 数据存储
- **CSV格式**：适合Excel打开和分析
- **JSON格式**：保留完整数据结构
- **自动命名**：根据时间戳自动生成文件名

### 4. 数据分析
- 统计信息：总数、平均数、转发率等
- 数据过滤：按点赞数、评论数、关键词过滤
- 排序分析：点赞TOP榜单

---

## 文件说明

### 核心文件

| 文件名 | 说明 |
|--------|------|
| `weibo_crawler.py` | 核心爬虫类，包含所有抓取逻辑 |
| `weibo_crawler_config.py` | 配置文件，集中管理参数 |
| `weibo_crawler_demo.py` | 使用示例程序，交互式菜单 |

### 使用建议

- **新手**：运行 `weibo_crawler_demo.py`，按照菜单提示操作
- **开发者**：参考 `weibo_crawler.py`，集成到自己的项目中
- **高级用户**：修改 `weibo_crawler_config.py` 自定义配置

---

## 快速开始

### 步骤1：获取Cookie（必需）

微博需要登录才能访问数据，必须先获取Cookie：

#### 方法一：浏览器获取（推荐）

1. 打开Chrome浏览器，访问 [weibo.com](https://weibo.com) 并登录
2. 按 `F12` 打开开发者工具
3. 切换到 `Network`（网络）标签
4. 刷新页面，找到任意请求
5. 点击请求，在右侧 `Headers` 中找到 `Cookie` 字段
6. 复制整个Cookie值（很长的一串）

#### 方法二：使用插件

1. 安装浏览器插件 "EditThisCookie"
2. 登录微博后，点击插件图标
3. 点击 `Export` 复制Cookie

### 步骤2：安装依赖

```bash
pip install requests
```

### 步骤3：运行示例程序

```bash
python weibo_crawler_demo微博爬虫使用示例.py
```

按照菜单提示选择功能：

```
1. 抓取单个用户的微博
2. 批量抓取多个用户的微博
3. 带过滤条件的抓取
4. 数据分析
5. 使用高级爬虫（支持代理）
```

### 步骤4：开始抓取

选择示例1，按照提示：
1. 输入Cookie（从步骤1获取的）
2. 输入要抓取的用户ID
3. 等待抓取完成
4. 数据自动保存为CSV和JSON文件

---

## 详细使用教程

### 方式一：使用示例程序（推荐新手）

#### 1. 抓取单个用户

```bash
python weibo_crawler_demo微博爬虫使用示例.py
```

选择 `1`，然后：
- 输入Cookie
- 输入用户ID
- 等待完成

#### 2. 批量抓取多个用户

选择 `2`，然后：
- 输入Cookie
- 输入多个用户ID（每行一个）
- 空行结束输入
- 等待批量抓取完成

#### 3. 带过滤条件抓取

选择 `3`，可以：
- 过滤原创微博
- 按点赞数过滤
- 按关键词过滤

### 方式二：使用核心类（推荐开发者）

```python
from weibo_crawler微博爬虫程序 import WeiboCrawler

# 创建爬虫实例
crawler = WeiboCrawler()

# 配置参数
crawler.set_config(
    delay_range=(3, 6),  # 3-6秒随机延时
    retry_times=3,  # 重试3次
    max_weibo=50  # 最多抓取50条
)

# 设置Cookie
cookie = "YOUR_COOKIE_HERE"
crawler.set_cookie(cookie)

# 抓取用户微博
uid = "1234567890"
crawler.crawl_all(uid, max_pages=3)

# 显示统计
crawler.print_statistics()

# 保存数据
crawler.save_to_csv("my_weibo.csv")
crawler.save_to_json("my_weibo.json")
```

### 方式三：使用配置文件

```python
from weibo_crawler_config微博爬虫配置 import CrawlerConfig, WeiboCrawler

# 修改配置文件中的参数
# CrawlerConfig.COOKIE = "YOUR_COOKIE"
# CrawlerConfig.TARGET_UIDS = ["uid1", "uid2"]

# 使用配置
crawler = WeiboCrawler()
crawler.set_cookie(CrawlerConfig.COOKIE)

# 批量抓取
for uid in CrawlerConfig.TARGET_UIDS:
    crawler.clear_data()
    crawler.crawl_all(uid, max_pages=CrawlerConfig.MAX_PAGES)
    crawler.save_to_csv(f"weibo_{uid}.csv")
```

---

## API文档

### WeiboCrawler 类

#### 初始化

```python
crawler = WeiboCrawler()
```

#### 配置方法

##### set_config(delay_range, retry_times, max_weibo)

配置爬虫参数。

**参数：**
- `delay_range` (tuple): 请求延时范围（最小值, 最大值），单位秒
- `retry_times` (int): 失败重试次数
- `max_weibo` (int): 最多抓取微博数量

**示例：**
```python
crawler.set_config(delay_range=(2, 5), retry_times=3, max_weibo=100)
```

##### set_cookie(cookie)

设置微博Cookie。

**参数：**
- `cookie` (str): Cookie字符串

**示例：**
```python
crawler.set_cookie("SUB=_2A25...")
```

#### 抓取方法

##### crawl_user_weibos(uid, page)

抓取指定用户的微博（单页）。

**参数：**
- `uid` (str): 用户ID
- `page` (int): 页码

**返回：**
- List[Dict]: 微博数据列表

**示例：**
```python
weibos = crawler.crawl_user_weibos("1234567890", page=1)
```

##### crawl_all(uid, max_pages)

抓取用户所有微博（多页）。

**参数：**
- `uid` (str): 用户ID
- `max_pages` (int): 最多抓取页数

**返回：**
- List[Dict]: 所有微博数据

**示例：**
```python
weibos = crawler.crawl_all("1234567890", max_pages=5)
```

#### 数据存储方法

##### save_to_csv(filename)

保存数据到CSV文件。

**参数：**
- `filename` (str, optional): 文件名，默认自动生成

**示例：**
```python
crawler.save_to_csv("weibo_data.csv")
```

##### save_to_json(filename, indent)

保存数据到JSON文件。

**参数：**
- `filename` (str, optional): 文件名，默认自动生成
- `indent` (int): JSON缩进空格数，默认2

**示例：**
```python
crawler.save_to_json("weibo_data.json", indent=4)
```

#### 数据分析方法

##### get_statistics()

获取数据统计信息。

**返回：**
- Dict: 统计信息字典

**示例：**
```python
stats = crawler.get_statistics()
print(stats)
# {'total_weibos': 50, 'avg_attitudes': 100.5, ...}
```

##### print_statistics()

打印统计信息到控制台。

**示例：**
```python
crawler.print_statistics()
```

##### clear_data()

清空已抓取的数据。

**示例：**
```python
crawler.clear_data()
```

### WeiboCrawlerAdvanced 类

继承自 `WeiboCrawler`，增加了代理支持。

#### set_proxy(proxy_url)

设置代理服务器。

**参数：**
- `proxy_url` (str): 代理URL，格式如 `http://127.0.0.1:7890`

**示例：**
```python
crawler = WeiboCrawlerAdvanced()
crawler.set_proxy("http://127.0.0.1:7890")
```

---

## 常见问题

### Q1: 提示"被反爬虫拦截"

**原因：** 请求频率过高或Cookie失效

**解决方案：**
1. 增加延时：`crawler.set_config(delay_range=(5, 10))`
2. 更新Cookie：重新获取最新的Cookie
3. 减少抓取数量：降低 `max_weibo` 参数
4. 使用代理：切换IP地址

### Q2: Cookie如何获取？

**参考上面的"快速开始"部分**

### Q3: 如何获取用户ID？

**方法一：**
1. 访问用户微博主页
2. URL中包含用户ID，如：`weibo.com/u/1234567890`

**方法二：**
1. 右键点击用户头像
2. 选择"检查"
3. 在HTML中查找 `data-user-id` 属性

### Q4: 数据抓取不全？

**原因：** 微博可能限制了访问或Cookie权限不足

**解决方案：**
1. 确保Cookie有效且权限足够
2. 尝试增加 `max_pages` 参数
3. 检查用户是否设置了隐私保护

### Q5: 如何抓取热门话题？

**当前版本主要支持用户微博抓取，搜索功能需要根据API调整**

可以通过搜索用户相关话题来间接获取：

```python
# 找到发布该话题的用户
uid = "topic_poster_uid"
crawler.crawl_all(uid)
```

### Q6: CSV文件乱码？

**解决方案：**
1. 使用Excel打开时选择"UTF-8"编码
2. 或使用记事本、VS Code等编辑器打开
3. CSV文件使用UTF-8 BOM编码，应该不会乱码

---

## 注意事项

### 法律合规

⚠️ **重要提示：**

1. **遵守robots.txt**：请检查微博的robots.txt文件
2. **数据使用**：仅用于学习研究，不得用于商业用途
3. **频率控制**：避免高频请求，给服务器造成压力
4. **隐私保护**：不要抓取和传播他人隐私信息
5. **Cookie安全**：妥善保管Cookie，不要分享给他人

### 技术建议

1. **使用小号测试**：避免影响主号使用
2. **控制频率**：建议延时3-6秒
3. **定期更新Cookie**：Cookie有时效性
4. **备份Cookie**：保存多个Cookie备用
5. **异常处理**：程序已包含异常处理，注意查看日志

### 最佳实践

1. **分批抓取**：大量数据分时段抓取
2. **数据验证**：抓取后验证数据完整性
3. **定期维护**：更新代码适应API变化
4. **学习交流**：加入技术社区交流经验

---

## 进阶用法

### 1. 定时抓取

```python
import schedule
import time

def crawl_job():
    crawler = WeiboCrawler()
    crawler.set_cookie("YOUR_COOKIE")
    crawler.crawl_all("uid", max_pages=3)
    crawler.save_to_csv()

# 每小时抓取一次
schedule.every().hour.do(crawl_job)

while True:
    schedule.run_pending()
    time.sleep(60)
```

### 2. 数据可视化

```python
import matplotlib.pyplot as plt
import pandas as pd

# 读取CSV
df = pd.read_csv('weibo_data.csv')

# 绘制点赞数分布
df['attitudes_count'].hist(bins=20)
plt.title('点赞数分布')
plt.show()
```

### 3. 情感分析

```python
from snownlp import SnowNLP

for weibo in crawler.weibo_data:
    text = weibo['text']
    s = SnowNLP(text)
    sentiment = s.sentiments  # 0-1, 越接近1越正面
    print(f"情感得分: {sentiment:.2f}")
```

---

## 更新日志

### v1.0 (2024-01-01)
- 初始版本发布
- 支持基础数据抓取
- 包含反爬机制
- 支持CSV/JSON导出

---

## 技术支持

如有问题，请：
1. 查看本文档的"常见问题"部分
2. 检查代码注释
3. 查看示例程序
4. 参考API文档

---

## 许可证

本程序仅供学习交流使用，请勿用于商业用途。使用本程序产生的任何后果由使用者自行承担。

---

**祝使用愉快！**
