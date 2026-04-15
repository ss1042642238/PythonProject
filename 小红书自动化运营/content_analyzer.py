"""
内容分析模块 - 分析爆款内容规律
"""
import jieba
import jieba.analyse
from collections import Counter
from typing import List, Dict
from utils.logger import log
from config import TRACK_INFO


class ContentAnalyzer:
    """内容分析类"""

    def __init__(self):
        """初始化"""
        # 加载停用词
        self.stop_words = self._load_stop_words()
        log.info("内容分析器初始化完成")

    def _load_stop_words(self) -> set:
        """加载停用词"""
        stop_words = {
            '的', '了', '在', '是', '我', '有', '和', '就', '不', '人',
            '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去',
            '你', '会', '着', '没有', '看', '好', '自己', '这'
        }
        return stop_words

    def analyze_titles(self, notes: List[Dict]) -> Dict:
        """
        分析标题关键词

        Args:
            notes: 笔记列表

        Returns:
            关键词统计结果
        """
        log.info("分析标题关键词...")

        all_titles = ' '.join([note.get('title', '') for note in notes])

        # 提取关键词
        keywords = jieba.analyse.extract_tags(
            all_titles,
            topK=50,
            withWeight=True
        )

        # 过滤停用词
        filtered_keywords = [
            (word, weight) for word, weight in keywords
            if word not in self.stop_words and len(word) >= 2
        ]

        log.info(f"提取到 {len(filtered_keywords)} 个高频标题关键词")

        return {
            'top_keywords': filtered_keywords[:20],
            'all_keywords': filtered_keywords
        }

    def analyze_tags(self, notes: List[Dict]) -> Dict:
        """
        分析标签

        Args:
            notes: 笔记列表

        Returns:
            标签统计结果
        """
        log.info("分析标签...")

        all_tags = []
        for note in notes:
            tags = note.get('tags', [])
            all_tags.extend(tags)

        # 统计标签频率
        tag_counter = Counter(all_tags)

        # 排序
        sorted_tags = tag_counter.most_common(50)

        log.info(f"统计到 {len(sorted_tags)} 个标签")

        return {
            'top_tags': sorted_tags[:20],
            'all_tags': sorted_tags
        }

    def analyze_publish_time(self, notes: List[Dict]) -> Dict:
        """
        分析发布时间

        Args:
            notes: 笔记列表

        Returns:
            发布时间分析结果
        """
        log.info("分析发布时间...")

        hours = []
        for note in notes:
            publish_time = note.get('publish_time')
            if publish_time:
                hours.append(publish_time.hour)

        if not hours:
            return {'message': '无时间数据'}

        # 统计每个小时的发布数量
        hour_counter = Counter(hours)

        # 找出最佳发布时段
        top_hours = hour_counter.most_common(5)

        return {
            'top_hours': top_hours,
            'hour_distribution': dict(hour_counter)
        }

    def analyze_image_count(self, notes: List[Dict]) -> Dict:
        """
        分析图片数量

        Args:
            notes: 笔记列表

        Returns:
            图片数量统计
        """
        log.info("分析图片数量...")

        image_counts = []
        for note in notes:
            images = note.get('images', [])
            image_counts.append(len(images))

        if not image_counts:
            return {'message': '无图片数据'}

        # 统计
        count_counter = Counter(image_counts)

        return {
            'count_distribution': dict(count_counter),
            'average': sum(image_counts) / len(image_counts),
            'median': sorted(image_counts)[len(image_counts) // 2],
            'most_common': count_counter.most_common(1)[0][0] if count_counter else 0
        }

    def analyze_content_length(self, notes: List[Dict]) -> Dict:
        """
        分析内容长度

        Args:
            notes: 笔记列表

        Returns:
            内容长度统计
        """
        log.info("分析内容长度...")

        lengths = []
        for note in notes:
            content = note.get('content', '')
            lengths.append(len(content))

        if not lengths:
            return {'message': '无内容数据'}

        return {
            'average': sum(lengths) / len(lengths),
            'max': max(lengths),
            'min': min(lengths),
            'median': sorted(lengths)[len(lengths) // 2]
        }

    def analyze_interaction(self, notes: List[Dict]) -> Dict:
        """
        分析互动数据

        Args:
            notes: 笔记列表

        Returns:
            互动数据统计
        """
        log.info("分析互动数据...")

        like_counts = [note.get('like_count', 0) for note in notes]
        collect_counts = [note.get('collect_count', 0) for note in notes]
        comment_counts = [note.get('comment_count', 0) for note in notes]

        return {
            'like': {
                'average': sum(like_counts) / len(like_counts) if like_counts else 0,
                'max': max(like_counts) if like_counts else 0,
                'min': min(like_counts) if like_counts else 0,
            },
            'collect': {
                'average': sum(collect_counts) / len(collect_counts) if collect_counts else 0,
                'max': max(collect_counts) if collect_counts else 0,
                'min': min(collect_counts) if collect_counts else 0,
            },
            'comment': {
                'average': sum(comment_counts) / len(comment_counts) if comment_counts else 0,
                'max': max(comment_counts) if comment_counts else 0,
                'min': min(comment_counts) if comment_counts else 0,
            }
        }

    def full_analysis(self, notes: List[Dict]) -> Dict:
        """
        完整分析

        Args:
            notes: 笔记列表

        Returns:
            完整分析报告
        """
        log.info(f"开始完整分析 {len(notes)} 条笔记...")

        if not notes:
            return {'message': '没有数据可分析'}

        return {
            'note_count': len(notes),
            'title_analysis': self.analyze_titles(notes),
            'tag_analysis': self.analyze_tags(notes),
            'time_analysis': self.analyze_publish_time(notes),
            'image_analysis': self.analyze_image_count(notes),
            'length_analysis': self.analyze_content_length(notes),
            'interaction_analysis': self.analyze_interaction(notes),
        }

    def generate_analysis_report(self, analysis: Dict) -> str:
        """
        生成分析报告

        Args:
            analysis: 分析结果

        Returns:
            文本报告
        """
        report = []
        report.append("=" * 60)
        report.append("小红书爆款内容分析报告")
        report.append("=" * 60)
        report.append(f"\n分析笔记数量: {analysis['note_count']}")

        # 标题关键词
        title_analysis = analysis.get('title_analysis', {})
        top_keywords = title_analysis.get('top_keywords', [])
        if top_keywords:
            report.append("\n【高频标题关键词】")
            for i, (word, weight) in enumerate(top_keywords[:10], 1):
                report.append(f"{i}. {word} (权重: {weight:.2f})")

        # 热门标签
        tag_analysis = analysis.get('tag_analysis', {})
        top_tags = tag_analysis.get('top_tags', [])
        if top_tags:
            report.append("\n【热门标签】")
            for i, (tag, count) in enumerate(top_tags[:10], 1):
                report.append(f"{i}. {tag} (使用次数: {count})")

        # 最佳发布时段
        time_analysis = analysis.get('time_analysis', {})
        top_hours = time_analysis.get('top_hours', [])
        if top_hours:
            report.append("\n【最佳发布时段】")
            for hour, count in top_hours:
                report.append(f"{hour:02d}:00 - {count} 篇")

        # 图片数量
        image_analysis = analysis.get('image_analysis', {})
        if 'most_common' in image_analysis:
            report.append(f"\n【最佳图片数量】 {image_analysis['most_common']} 张")

        # 内容长度
        length_analysis = analysis.get('length_analysis', {})
        if 'average' in length_analysis:
            report.append(f"\n【平均内容长度】 {int(length_analysis['average'])} 字")

        # 互动数据
        interaction = analysis.get('interaction_analysis', {})
        if 'like' in interaction:
            report.append("\n【互动数据】")
            report.append(f"平均点赞: {int(interaction['like']['average'])}")
            report.append(f"平均收藏: {int(interaction['collect']['average'])}")
            report.append(f"平均评论: {int(interaction['comment']['average'])}")

        report.append("\n" + "=" * 60)

        return '\n'.join(report)


# 测试代码
if __name__ == '__main__':
    # 模拟数据
    test_notes = [
        {
            'title': '面试官最爱问的10个问题,第3个必考!',
            'content': '今天给大家分享面试技巧,希望对大家有帮助。',
            'tags': ['面试技巧', '职场干货', '面试必看'],
            'publish_time': datetime.now().replace(hour=20),
            'images': ['img1.jpg', 'img2.jpg', 'img3.jpg'],
            'like_count': 1500,
            'collect_count': 800,
            'comment_count': 120,
        },
        {
            'title': '职场穿搭显气质,这3套照着穿就够了',
            'content': '职场新人穿搭指南,教你如何穿出气质。',
            'tags': ['职场穿搭', '通勤穿搭', '职场干货'],
            'publish_time': datetime.now().replace(hour=18),
            'images': ['img1.jpg', 'img2.jpg'],
            'like_count': 800,
            'collect_count': 400,
            'comment_count': 80,
        }
    ]

    analyzer = ContentAnalyzer()
    analysis = analyzer.full_analysis(test_notes)
    report = analyzer.generate_analysis_report(analysis)

    print(report)
