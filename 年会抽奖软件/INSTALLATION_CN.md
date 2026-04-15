# 年会抽奖软件 - 安装和运行指南

## 问题说明

如果您之前遇到bat文件乱码问题，我已经重新创建了无中文的bat文件来解决编码问题。

## 快速开始（推荐）

### 方法一：使用简化启动脚本（最简单）

1. 双击 `quick_start.bat` 文件
2. 如果没有安装PyQt5，会自动安装
3. 程序启动

### 方法二：使用安装脚本

1. 双击 `install.bat` 安装依赖
2. 双击 `start.bat` 启动程序

### 方法三：使用命令行

```bash
cd 年会抽奖软件

# 安装依赖
pip install PyQt5

# 运行程序
python lucky_draw.py
```

## 文件说明

- **lucky_draw.py** - 主程序
- **quick_start.bat** - 简化启动脚本（推荐）
- **start.bat** - 完整启动脚本
- **install.bat** - 依赖安装脚本
- **customize_names.py** - 自定义名单生成器
- **requirements.txt** - 依赖列表

## 系统要求

- Python 3.7 或更高版本
- PyQt5 库

## 故障排除

### 1. 提示 "Python not found"

**解决方法**：
- 下载安装 Python: https://www.python.org/downloads/
- 安装时勾选 "Add Python to PATH"
- 重新运行启动脚本

### 2. 提示 "Failed to install PyQt5"

**解决方法**：
```bash
# 使用国内镜像源安装
pip install PyQt5 -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 3. 程序启动后闪退

**解决方法**：
- 使用 `quick_start.bat` 启动，它会显示错误信息
- 检查是否安装了Python和PyQt5

### 4. 界面显示乱码

**解决方法**：
- 确保系统支持中文显示
- 更新显卡驱动

## 自定义名单

### 方法一：使用生成器

```bash
python customize_names.py
```

### 方法二：手动编辑

打开 `customize_names.py` 文件，修改 `CUSTOM_NAMES` 列表：

```python
CUSTOM_NAMES = [
    "张三",
    "李四",
    "王五",
    # 添加更多名字...
]
```

然后将生成的代码复制到 `lucky_draw.py` 的 `get_default_names()` 方法中。

## 功能说明

- **开始抽奖**：点击绿色按钮开始
- **停止抽奖**：点击红色按钮停止（或等待5秒自动停止）
- **重置**：点击灰色按钮重置所有记录
- **烟花特效**：中奖时自动显示烟花

## 技术支持

如有问题，请检查：
1. Python版本是否 >= 3.7
2. PyQt5是否正确安装
3. 是否有足够的权限运行程序

祝您使用愉快！🎉
