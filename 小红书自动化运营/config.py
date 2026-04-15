"""
小红书自动化运营 - 配置文件
"""
import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).parent

# 职场成长赛道配置
TRACK_INFO = {
    'name': '职场成长',
    'keywords': [
        '面试技巧', '职场穿搭', 'PPT制作', 'Excel技巧', '职场沟通',
        '办公软件', '副业赚钱', '职场提升', '面试经验', '简历优化',
        '时间管理', '办公效率', '会议技巧', '汇报技巧', '团队协作',
        '职场礼仪', '领导力', '项目管理', '新人职场', '转正述职'
    ],
    'hot_topics': [
        '面试必看', '职场干货', '新手职场', '职场避坑', '涨薪技巧',
        '升职攻略', '办公室生存', '职场情商', '效率工具', '副业推荐'
    ],
    'target_audience': '职场新人、大学生、应届毕业生',
    'content_type': '图文',  # 不涉及视频
    'non_real_person': True  # 非真人出镜
}

# 爬虫配置
CRAWLER_CONFIG = {
    'base_url': 'https://edith.xiaohongshu.com/api/sns/web/v3/search/notes',
    'detail_url': 'https://edith.xiaohongshu.com/api/sns/web/v1/feed',

    # 请求配置
    'headers': {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Referer': 'https://www.xiaohongshu.com/',
        'Origin': 'https://www.xiaohongshu.com',
    },

    # 请求延迟 (秒)
    'request_delay': (3, 6),

    # 重试次数
    'retry_times': 3,

    # 每次搜索结果数量
    'page_size': 20,

    # 最大抓取页数
    'max_pages': 5,

    # 爆款判定标准
    'hot_threshold': {
        'high': {'like': 1000, 'collect': 500},  # 高质量
        'medium': {'like': 500, 'collect': 200},  # 中等质量
        'potential': {'like': 100, 'collect': 50}  # 潜力内容
    },

    # 近期内容判定 (天数)
    'recent_days': 7,
}

# Cookie池配置
COOKIE_POOL_CONFIG = {
    'min_size': 5,  # 最小Cookie数量
    'max_size': 20,  # 最大Cookie数量
    'check_interval': 3600,  # Cookie检查间隔 (秒)
    'cookie_file': BASE_DIR / 'data' / 'cookies.json',
}

# 代理池配置
PROXY_POOL_CONFIG = {
    'min_size': 3,
    'max_size': 10,
    'check_interval': 1800,  # 代理检查间隔 (秒)
    'proxy_file': BASE_DIR / 'data' / 'proxies.json',
}

# 数据库配置
DB_CONFIG = {
    'mysql': {
        'host': 'localhost',
        'port': 3306,
        'user': 'root',
        'password': '123456',
        'database': 'xiaohongshu_career',
        'charset': 'utf8mb4',
    },
    'redis': {
        'host': 'localhost',
        'port': 6379,
        'db': 0,
        'password': '',
    }
}

# 定时任务配置
SCHEDULER_CONFIG = {
    # 数据采集任务
    'crawler': {
        'job_type': 'interval',
        'hours': 6,  # 每6小时执行一次
        'description': '定时抓取职场成长赛道爆款内容',
    },

    # 内容改写任务
    'rewriter': {
        'job_type': 'cron',
        'hours': '2,8,14,20',  # 每天4个时段
        'minute': 0,
        'description': '定时改写生成新内容',
    },

    # 自动发布任务 (黄金时段)
    'publisher': {
        'job_type': 'cron',
        # 早晚高峰 + 午休 + 晚间黄金时段
        'hours': '7,8,9,12,13,14,18,19,20,21,22',
        'minute': 0,  # 会在代码中随机化
        'description': '定时自动发布内容',
        'max_daily_posts': 3,  # 每天最多发布3篇
    },
}

# 内容改写配置
REWRITER_CONFIG = {
    # 标题改写风格
    'title_styles': [
        'emotional',    # 情感共鸣型
        'curiosity',    # 悬念好奇型
        'benefit',      # 利益引导型
        'comparison',   # 对比反差型
        'list',         # 清单整理型
    ],

    # 目标原创度 (0-100)
    'target_originality': 70,

    # 同义词替换率
    'synonym_replace_rate': 0.3,

    # 每天生成内容数量
    'daily_generate_count': 10,
}

# 自动发布配置
PUBLISHER_CONFIG = {
    # 浏览器配置
    'browser': 'chrome',  # chrome or edge

    # 登录方式
    'login_method': 'qr',  # qr: 扫码登录, account: 账号密码

    # 图片配置
    'image': {
        'min_width': 1000,
        'min_height': 1000,
        'max_size': 10,  # MB
        'format': ['jpg', 'jpeg', 'png'],
    },

    # 标签配置
    'tags': {
        'min_count': 3,
        'max_count': 8,
        'required_tags': ['职场干货', '职场新人', '职场成长'],
    },

    # 自动发布间隔 (秒)
    'publish_interval': 60,

    # 数据目录
    'data_dir': BASE_DIR / 'data',
    'image_dir': BASE_DIR / 'data' / 'images',
    'draft_dir': BASE_DIR / 'data' / 'drafts',
}

# 日志配置
LOG_CONFIG = {
    'level': 'INFO',
    'log_file': BASE_DIR / 'logs' / 'app.log',
    'rotation': '100 MB',
    'retention': '30 days',
}

# 数据存储配置
STORAGE_CONFIG = {
    # Excel导出配置
    'export_dir': BASE_DIR / 'data' / 'exports',
    'export_filename': '职场成长内容_{date}.xlsx',
}

# 职场成长专属配置
CAREER_CONFIG = {
    # 内容主题模板
    'content_templates': {
        '面试技巧': [
            '面试官最爱问的{number}个问题,第{num}个必考!',
            '3年面试官经验,这样回答{keyword}offer拿到手软',
            '90%的人都会错!{keyword}正确回答方式',
        ],
        '职场穿搭': [
            '职场穿搭显气质,这几套{keyword}照着穿就够了',
            '通勤穿搭公式,3分钟搞定{keyword}',
            '职场新人必备,这{number}套穿搭不出错',
        ],
        '办公技巧': [
            '高手都在用!{keyword}这{number}个技巧效率提升10倍',
            '别再加班了!{keyword}这招搞定一天工作量',
            '3年经验总结,{keyword}正确打开方式',
        ],
    },

    # 高频关键词
    'high_frequency_keywords': [
        '必看', '干货', '攻略', '技巧', '方法',
        '经验', '建议', '避坑', '提升', '涨薪',
        '升职', '效率', '神器', '必备', '推荐',
    ],

    # 爆款标题关键词
    'hot_title_keywords': [
        '绝了', '惊艳', '必看', '太香了', '没想到',
        '居然', '竟然', '终于', '搞定', '拿捏',
    ],
}

# 创建必要的目录
def init_directories():
    """初始化项目目录"""
    directories = [
        BASE_DIR / 'data',
        BASE_DIR / 'data' / 'images',
        BASE_DIR / 'data' / 'drafts',
        BASE_DIR / 'data' / 'exports',
        BASE_DIR / 'logs',
        BASE_DIR / 'database',
    ]
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)

# 初始化
init_directories()
