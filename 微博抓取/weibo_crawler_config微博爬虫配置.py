"""
微博爬虫配置文件
集中管理爬虫的各项配置参数
"""

class CrawlerConfig:
    """爬虫配置类"""

    # ========== 基础配置 ==========
    # Cookie（必需！从浏览器获取）
    COOKIE = "XSRF-TOKEN=SmqLbVTJUYhKF7lJWf_OtgHa; SCF=ApITaTxAaHYxxai3EQC1FaeSVg_7q_e2SC8kjbpiey3D7QkJ0-7cVQXGPqiblaldOw5q6CH_8mZXImBVm1nm6WA.; SUB=_2A25EsrRVDeRhGeVO71oS8S3Pzj-IHXVnzkmdrDV8PUNbmtAbLXKskW9NTZZIDnYEE0BhqWja6N3CzdZLfaZsJk_f; SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9W5leiQXHCi9sP_SBexApDse5NHD95Q0ehBRe020e0-0Ws4DqcjUCXXLxKnL12zL12qLxK-LBKBLBKMLxK-LB.eLB.2t; ALF=02_1776177413; WBPSESS=kvAGaynaGZ1zkzCZ4GQGruixx19dCA7hWHSt44cfhwn4Mq3GZ9ggUy_SEti8OCI4qKpSw0uugCgo9Ptb281QcKSWsJyQRIXOvJiAOEfCCUK_x_7EGjpP7j2OkP3T--Yb5VrrWenxojDCFMxxShMxOw==; _s_tentry=weibo.com; Apache=4087690432716.868.1773585815418; SINAGLOBAL=4087690432716.868.1773585815418; ULV=1773585815427:1:1:1:4087690432716.868.1773585815418:"  # 请在这里填写您的Cookie

    # 请求延时范围（秒），用于反爬
    REQUEST_DELAY_MIN = 2
    REQUEST_DELAY_MAX = 6

    # 失败重试次数
    RETRY_TIMES = 3

    # 单次抓取最多微博数量
    MAX_WEIBO = 50

    # 单个用户最多抓取页数
    MAX_PAGES = 15

    # 请求超时时间（秒）
    REQUEST_TIMEOUT = 10

    # ========== 目标配置 ==========
    # 要抓取的用户ID列表
    TARGET_UIDS = [
        # 示例用户ID（请替换为实际ID）
        "2948118024",
        "2210552972",
    ]

    # 搜索关键词（可选）
    SEARCH_KEYWORDS = [
        # "人工智能",
        # "Python编程",
        # "科技新闻",
    ]

    # ========== 存储配置 ==========
    # 数据保存目录
    SAVE_DIR = "./weibo_data"

    # CSV文件名前缀
    CSV_PREFIX = "weibo_data"

    # JSON文件名前缀
    JSON_PREFIX = "weibo_data"

    # 是否同时保存CSV和JSON
    SAVE_BOTH_FORMATS = True

    # ========== 代理配置（可选）==========
    # 代理服务器地址
    PROXY_URL = ""  # 例如: "http://127.0.0.1:7890"

    # 是否使用代理
    USE_PROXY = False

    # ========== 用户代理配置 ==========
    # User-Agent列表（随机轮换）
    USER_AGENTS = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
    ]

    # ========== 日志配置 ==========
    # 是否启用日志
    ENABLE_LOG = True

    # 日志文件路径
    LOG_FILE = "weibo_crawler.log"

    # 日志级别：DEBUG, INFO, WARNING, ERROR
    LOG_LEVEL = "INFO"

    # ========== 数据过滤配置 ==========
    # 最小点赞数（过滤低于此值的微博）
    MIN_ATTITUDES = 0

    # 最小评论数（过滤低于此值的微博）
    MIN_COMMENTS = 0

    # 是否只抓取原创微博（过滤转发）
    ORIGINAL_ONLY = False

    # 是否包含图片
    WITH_PICS = None  # None=全部, True=只包含图片, False=不包含图片

    # ========== 时间范围配置 ==========
    # 开始日期（格式: YYYY-MM-DD）
    START_DATE = None  # None=不限制

    # 结束日期（格式: YYYY-MM-DD）
    END_DATE = None  # None=不限制


# 便捷函数
def get_config():
    """获取配置实例"""
    return CrawlerConfig


def validate_config():
    """
    验证配置是否有效

    Returns:
        bool: 配置是否有效
    """
    config = CrawlerConfig()

    if not config.COOKIE:
        print("警告: Cookie未设置！请先设置Cookie")
        return False

    if not config.TARGET_UIDS and not config.SEARCH_KEYWORDS:
        print("警告: 未设置目标用户ID或搜索关键词")
        return False

    return True


if __name__ == "__main__":
    # 测试配置
    print("配置验证...")
    if validate_config():
        print("[OK] 配置有效")
    else:
        print("[ERROR] 配置无效，请检查配置文件")
