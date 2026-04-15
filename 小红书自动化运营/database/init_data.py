"""
数据库初始化脚本
"""
import pymysql
from pathlib import Path
from config import DB_CONFIG, BASE_DIR
from utils.logger import log


def init_database():
    """初始化数据库"""
    try:
        # 连接MySQL
        connection = pymysql.connect(
            host=DB_CONFIG['mysql']['host'],
            port=DB_CONFIG['mysql']['port'],
            user=DB_CONFIG['mysql']['user'],
            password=DB_CONFIG['mysql']['password'],
            charset=DB_CONFIG['mysql']['charset']
        )

        cursor = connection.cursor()

        # 读取SQL文件
        schema_file = BASE_DIR / 'database' / 'schema.sql'

        with open(schema_file, 'r', encoding='utf-8') as f:
            sql_script = f.read()

        # 执行SQL
        for statement in sql_script.split(';'):
            if statement.strip():
                cursor.execute(statement)

        connection.commit()

        log.info("数据库初始化完成")

        # 显示创建的表
        cursor.execute(f"SHOW TABLES FROM {DB_CONFIG['mysql']['database']}")
        tables = cursor.fetchall()

        log.info(f"已创建 {len(tables)} 个数据表:")
        for table in tables:
            log.info(f"  - {table[0]}")

        cursor.close()
        connection.close()

        return True

    except Exception as e:
        log.error(f"数据库初始化失败: {e}", exc_info=True)
        return False


def test_connection():
    """测试数据库连接"""
    try:
        connection = pymysql.connect(
            host=DB_CONFIG['mysql']['host'],
            port=DB_CONFIG['mysql']['port'],
            user=DB_CONFIG['mysql']['user'],
            password=DB_CONFIG['mysql']['password'],
            database=DB_CONFIG['mysql']['database'],
            charset=DB_CONFIG['mysql']['charset']
        )

        cursor = connection.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()

        log.info(f"数据库连接成功,MySQL版本: {version[0]}")

        cursor.close()
        connection.close()

        return True

    except Exception as e:
        log.error(f"数据库连接失败: {e}")
        return False


if __name__ == '__main__':
    # 测试连接
    if test_connection():
        print("数据库连接正常")

        # 初始化数据库
        if init_database():
            print("数据库初始化成功")
        else:
            print("数据库初始化失败")
    else:
        print("数据库连接失败")
