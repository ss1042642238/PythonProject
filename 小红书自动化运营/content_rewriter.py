"""
内容改写模块 - 标题/文案/标签改写
"""
import random
import re
from typing import List, Dict, Tuple
from datetime import datetime
from utils.logger import log
from config import REWRITER_CONFIG, CAREER_CONFIG, TRACK_INFO


class ContentRewriter:
    """内容改写类"""

    def __init__(self):
        """初始化"""
        self.title_styles = REWRITER_CONFIG['title_styles']
        self.target_originality = REWRITER_CONFIG['target_originality']
        self.synonym_replace_rate = REWRITER_CONFIG['synonym_replace_rate']

        # 加载同义词库
        self.synonyms = self._load_synonyms()

        # 情绪词库
        self.emotional_words = CAREER_CONFIG['hot_title_keywords']

        log.info("内容改写器初始化完成")

    def _load_synonyms(self) -> dict:
        """加载同义词库"""
        return {
            # 动词类
            '推荐': ['力荐', '安利', '种草', '强推'],
            '分享': ['揭秘', '爆料', '公开', '曝光'],
            '学习': ['掌握', '学会', '精通', '解锁'],
            '了解': ['认识', '认知', '理解', '明白'],
            '提高': ['提升', '增强', '强化', '升级'],
            '帮助': ['助力', '助攻', '赋能', '助力'],
            '建议': ['推荐', '建议', '提议', '提议'],

            # 形容词类
            '好': ['绝', '棒', '强', '赞', '优秀', '出色', '卓越'],
            '多': ['超多', '巨多', '大量', '海量', 'N多'],
            '简单': ['轻松', '容易', '轻松搞定', '三步搞定'],
            '快速': ['秒速', '闪电', '极速', '快速'],
            '重要': ['关键', '核心', '必备', '必看'],
            '实用': ['好用', '管用', '有用', '生效', '见效'],

            # 名词类
            '方法': ['技巧', '秘籍', '诀窍', '攻略', '妙招'],
            '经验': ['心得', '干货', '精华', '秘籍'],
            '问题': ['难题', '困惑', '难题', '疑问'],
            '技巧': ['方法', '技能', '窍门', '秘籍'],
        }

    def rewrite_title(self, original_title: str, style: str = None) -> str:
        """
        改写标题

        Args:
            original_title: 原始标题
            style: 改写风格 (emotional/curiosity/benefit/comparison/list)

        Returns:
            改写后的标题
        """
        if not style:
            style = random.choice(self.title_styles)

        if style == 'emotional':
            return self._rewrite_emotional_title(original_title)
        elif style == 'curiosity':
            return self._rewrite_curiosity_title(original_title)
        elif style == 'benefit':
            return self._rewrite_benefit_title(original_title)
        elif style == 'comparison':
            return self._rewrite_comparison_title(original_title)
        elif style == 'list':
            return self._rewrite_list_title(original_title)
        else:
            return original_title

    def _rewrite_emotional_title(self, title: str) -> str:
        """情感共鸣型标题"""
        emotional_words = ['绝了', '惊艳', '太香了', '哭死', '笑死', '爱了', '必看']
        prefix = random.choice(emotional_words)
        return f"{prefix}!{title}"

    def _rewrite_curiosity_title(self, original: str) -> str:
        """悬念好奇型标题"""
        curiosity_patterns = [
            '没想到{title}还能这样',
            '{title},这个方法绝了',
            '居然还有这种{title}',
            '90%的人都不知道的{title}',
        ]

        # 提取关键词
        keywords = re.findall(r'[\u4e00-\u9fa5]{2,6}', original)[:2]
        keyword = keywords[0] if keywords else '技巧'

        template = random.choice(curiosity_patterns)
        return template.format(title=keyword)

    def _rewrite_benefit_title(self, original: str) -> str:
        """利益引导型标题"""
        benefit_patterns = [
            '{title},30天提升100%',
            '坚持{title},效果惊人',
            '{title},轻松搞定',
            '{title},效率提升10倍',
        ]

        # 提取关键词
        keywords = re.findall(r'[\u4e00-\u9fa5]{2,6}', original)[:2]
        keyword = keywords[0] if keywords else '技巧'

        template = random.choice(benefit_patterns)
        return template.format(title=keyword)

    def _rewrite_comparison_title(self, original: str) -> str:
        """对比反差型标题"""
        comparison_patterns = [
            '做对{title},效率提升10倍',
            '{title}前后对比,效果太明显了',
            '之前不会{title},现在轻松搞定',
            '用对{title},下班早2小时',
        ]

        # 提取关键词
        keywords = re.findall(r'[\u4e00-\u9fa5]{2,6}', original)[:2]
        keyword = keywords[0] if keywords else '技巧'

        template = random.choice(comparison_patterns)
        return template.format(title=keyword)

    def _rewrite_list_title(self, original: str) -> str:
        """清单整理型标题"""
        # 提取数字或生成随机数字
        numbers = [3, 5, 7, 10]
        number = random.choice(numbers)

        # 提取关键词
        keywords = re.findall(r'[\u4e00-\u9fa5]{2,6}', original)[:2]
        keyword = keywords[0] if keywords else '技巧'

        patterns = [
            f'{number}个{keyword}技巧,第{random.randint(1, number)}个最重要',
            f'{number}个{keyword}方法,新手必看',
            f'{number}个{keyword}秘诀,学会就能用',
        ]

        return random.choice(patterns)

    def rewrite_content(self, original_content: str) -> str:
        """
        改写正文内容

        Args:
            original_content: 原始内容

        Returns:
            改写后的内容
        """
        if not original_content:
            return ''

        content = original_content

        # 1. 同义词替换
        content = self._replace_synonyms(content)

        # 2. 调整句式
        content = self._adjust_sentence_structure(content)

        # 3. 添加语气词
        content = self._add_modal_particles(content)

        # 4. 调整段落顺序
        paragraphs = content.split('\n')
        if len(paragraphs) > 2:
            # 随机交换两个段落
            idx1, idx2 = random.sample(range(len(paragraphs)), 2)
            paragraphs[idx1], paragraphs[idx2] = paragraphs[idx2], paragraphs[idx1]
            content = '\n'.join(paragraphs)

        return content

    def _replace_synonyms(self, text: str) -> str:
        """同义词替换"""
        result = text

        for word, synonyms in self.synonyms.items():
            if word in result and isinstance(synonyms, list):
                if random.random() < self.synonym_replace_rate:
                    new_word = random.choice(synonyms)
                    result = result.replace(word, new_word, 1)  # 只替换一次

        return result

    def _adjust_sentence_structure(self, text: str) -> str:
        """调整句式结构"""
        # 替换连接词
        connectors = {
            '此外': ['另外', '再者', '还有'],
            '因此': ['所以', '因而', '故此'],
            '但是': ['不过', '然而', '只是'],
            '而且': ['同时', '并且', '加上'],
        }

        result = text

        for word, synonyms in connectors.items():
            if word in result:
                new_word = random.choice(synonyms)
                result = result.replace(word, new_word, 1)

        return result

    def _add_modal_particles(self, text: str) -> str:
        """添加语气词"""
        particles = ['呢', '呀', '吧', '哦', '啦', '哈']

        # 在句尾添加语气词
        sentences = re.split(r'[。！?]', text)
        result = ''

        for i, sentence in enumerate(sentences):
            if sentence.strip():
                if random.random() < 0.3:  # 30%概率添加语气词
                    particle = random.choice(particles)
                    result += sentence + particle + '。'
                else:
                    result += sentence + '。'

        return result

    def rewrite_tags(self, original_tags: List[str], keyword: str = None) -> List[str]:
        """
        改写标签

        Args:
            original_tags: 原始标签列表
            keyword: 关键词

        Returns:
            改写后的标签列表
        """
        # 必选标签
        required_tags = PUBLISHER_CONFIG['tags']['required_tags']

        # 热门标签
        hot_tags = TRACK_INFO['hot_topics'][:5]

        # 从原始标签中选择2-3个
        selected_original = random.sample(original_tags, min(3, len(original_tags)))

        # 添加必选标签
        all_tags = required_tags + selected_original + hot_tags

        # 去重
        all_tags = list(set(all_tags))

        # 限制数量
        min_count = PUBLISHER_CONFIG['tags']['min_count']
        max_count = PUBLISHER_CONFIG['tags']['max_count']
        final_tags = random.sample(all_tags, min(len(all_tags), max_count))

        # 如果标签不足,添加关键词相关标签
        if keyword and len(final_tags) < min_count:
            final_tags.append(keyword)
            final_tags.append('职场干货')

        return final_tags[:max_count]

    def calculate_originality(self, original: str, rewritten: str) -> float:
        """
        计算原创度

        Args:
            original: 原始文本
            rewritten: 改写后文本

        Returns:
            原创度评分 (0-100)
        """
        if not original or not rewritten:
            return 0

        # 简单的编辑距离计算
        original_len = len(original)
        rewritten_len = len(rewritten)

        # 计算相似度
        similar_chars = sum(1 for c in original if c in rewritten)
        similarity = similar_chars / max(original_len, rewritten_len)

        originality = (1 - similarity) * 100

        return round(originality, 2)

    def generate_full_note(self, hot_note: Dict) -> Dict:
        """
        生成完整改写笔记

        Args:
            hot_note: 爆款笔记数据

        Returns:
            改写后的笔记
        """
        # 随机选择改写风格
        title_style = random.choice(self.title_styles)

        # 改写标题
        new_title = self.rewrite_title(hot_note['title'], title_style)

        # 改写内容
        new_content = self.rewrite_content(hot_note['content'])

        # 改写标签
        keyword = hot_note.get('keyword', '职场')
        new_tags = self.rewrite_tags(hot_note.get('tags', []), keyword)

        # 计算原创度
        originality = self.calculate_originality(
            hot_note['content'],
            new_content
        )

        result = {
            'original_note_id': hot_note['note_id'],
            'title': new_title,
            'content': new_content,
            'tags': new_tags,
            'title_style': title_style,
            'originality_score': originality,
            'generate_time': datetime.now(),
            'status': 'pending',
        }

        log.info(f"生成笔记: {new_title[:30]}... 原创度: {originality}%")

        return result

    def batch_generate(self, hot_notes: List[Dict], count: int = 10) -> List[Dict]:
        """
        批量生成内容

        Args:
            hot_notes: 爆款笔记列表
            count: 生成数量

        Returns:
            生成的笔记列表
        """
        log.info(f"开始批量生成 {count} 条内容...")

        generated_notes = []

        for i in range(count):
            # 随机选择一个爆款笔记
            source_note = random.choice(hot_notes)

            # 生成新笔记
            new_note = self.generate_full_note(source_note)

            if new_note['originality_score'] >= self.target_originality:
                generated_notes.append(new_note)
            else:
                log.warning(f"原创度不足: {new_note['originality_score']}%")

        log.info(f"成功生成 {len(generated_notes)} 条内容 (原创度 >= {self.target_originality}%)")

        return generated_notes


# 导入配置
from config import PUBLISHER_CONFIG


# 测试代码
if __name__ == '__main__':
    # 测试数据
    test_note = {
        'note_id': 'test123',
        'title': '面试技巧:面试官最爱问的问题',
        'content': '今天给大家分享面试技巧。首先,要准备自我介绍。其次,要了解公司情况。最后,要准备好常见问题。',
        'tags': ['面试技巧', '职场干货', '面试必看'],
        'keyword': '面试技巧',
    }

    rewriter = ContentRewriter()

    # 测试标题改写
    print("【原始标题】", test_note['title'])
    for style in rewriter.title_styles:
        new_title = rewriter.rewrite_title(test_note['title'], style)
        print(f"【{style}】", new_title)

    # 测试内容改写
    print("\n【原始内容】", test_note['content'])
    new_content = rewriter.rewrite_content(test_note['content'])
    print("【改写内容】", new_content)

    # 测试标签改写
    new_tags = rewriter.rewrite_tags(test_note['tags'])
    print("\n【改写标签】", new_tags)

    # 测试完整生成
    full_note = rewriter.generate_full_note(test_note)
    print("\n【完整笔记】")
    print(f"标题: {full_note['title']}")
    print(f"原创度: {full_note['originality_score']}%")
    print(f"标签: {full_note['tags']}")
