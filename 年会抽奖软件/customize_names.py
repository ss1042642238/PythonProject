"""
自定义名单生成器
方便用户快速生成自定义名单
"""

# 请在此处填写参会人员名单
# 每行一个名字，支持中文
CUSTOM_NAMES = [
    "张伟",
    "王芳",
    "李娜",
    "刘洋",
    "陈静",
    "杨强",
    "赵敏",
    "黄磊",
    "周婷",
    "吴刚",
    "徐杰",
    "孙丽",
    "马超",
    "朱霞",
    "胡明",
    "郭琳",
    "林涛",
    "何平",
    "高山",
    "罗芳",
]

# 如需添加更多名字，继续在列表中添加即可
# 例如: CUSTOM_NAMES.append("新名字")

def get_custom_names():
    """获取自定义名单"""
    return CUSTOM_NAMES

def generate_code():
    """生成自定义名单的代码"""
    code_lines = ['    def get_default_names(self) -> List[str]:', '        """获取默认名单"""', '        return [']
    for name in CUSTOM_NAMES:
        code_lines.append(f'            "{name}",')
    code_lines.append('        ]')
    return '\n'.join(code_lines)

if __name__ == '__main__':
    print("="*60)
    print("自定义名单生成器")
    print("="*60)
    print(f"\n当前名单人数: {len(CUSTOM_NAMES)}")
    print("\n名单:")
    for i, name in enumerate(CUSTOM_NAMES, 1):
        print(f"  {i}. {name}")
    
    print("\n" + "="*60)
    print("复制以下代码到 lucky_draw.py 的 get_default_names 方法中:")
    print("="*60)
    print(generate_code())
    print("="*60)
