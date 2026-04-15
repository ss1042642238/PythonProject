"""
小红书 Cookie 配置助手
"""
import json
import os
from pathlib import Path

# Cookie 文件路径
COOKIE_FILE = Path(r'D:\Users\10426\PycharmProjects\PythonProject\小红书自动化运营\data\cookies.json')

def add_cookie_manual():
    """手动添加 Cookie"""
    print("=" * 60)
    print("小红书 Cookie 配置")
    print("=" * 60)
    print()
    print("获取 Cookie 步骤：")
    print("1. 用 Chrome/Edge 访问 https://www.xiaohongshu.com/")
    print("2. 登录你的小红书账号")
    print("3. 按 F12 打开开发者工具")
    print("4. 切换到 Network (网络) 标签")
    print("5. 刷新页面 (F5)")
    print("6. 点击任意请求，在 Headers 中找到 Cookie")
    print("7. 复制 Cookie 的全部内容")
    print()
    
    cookie = input("请粘贴 Cookie 内容（或输入 q 退出）: ").strip()
    
    if cookie.lower() == 'q':
        print("已取消")
        return
    
    if not cookie:
        print("Cookie 不能为空！")
        return
    
    # 加载现有 cookies
    cookies = []
    if COOKIE_FILE.exists():
        try:
            with open(COOKIE_FILE, 'r', encoding='utf-8') as f:
                cookies = json.load(f)
        except:
            cookies = []
    
    # 添加新 cookie
    from datetime import datetime
    cookie_entry = {
        'cookie': cookie,
        'status': 'active',
        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    cookies.append(cookie_entry)
    
    # 保存
    COOKIE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(COOKIE_FILE, 'w', encoding='utf-8') as f:
        json.dump(cookies, f, ensure_ascii=False, indent=2)
    
    print(f"✓ Cookie 添加成功！当前共有 {len(cookies)} 个 Cookie")


def show_cookies():
    """显示当前 Cookie"""
    if not COOKIE_FILE.exists():
        print("还没有添加任何 Cookie")
        return
    
    try:
        with open(COOKIE_FILE, 'r', encoding='utf-8') as f:
            cookies = json.load(f)
        
        print(f"当前共有 {len(cookies)} 个 Cookie:")
        for i, c in enumerate(cookies, 1):
            status = c.get('status', 'unknown')
            created = c.get('created_at', 'unknown')
            print(f"  {i}. 状态: {status}, 创建时间: {created}")
    except Exception as e:
        print(f"读取 Cookie 失败: {e}")


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'show':
        show_cookies()
    else:
        add_cookie_manual()
