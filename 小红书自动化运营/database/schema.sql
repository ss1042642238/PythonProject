-- 小红书自动化运营 - 数据库结构
-- 职场成长赛道专用

CREATE DATABASE IF NOT EXISTS xiaohongshu_career
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE xiaohongshu_career;

-- 1. 爆款内容表
CREATE TABLE hot_notes (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    note_id VARCHAR(50) UNIQUE NOT NULL COMMENT '笔记ID',
    title VARCHAR(500) NOT NULL COMMENT '标题',
    content TEXT COMMENT '正文内容',
    images JSON COMMENT '图片URL列表',
    tags JSON COMMENT '标签列表',
    author_id VARCHAR(50) COMMENT '作者ID',
    author_name VARCHAR(100) COMMENT '作者昵称',
    like_count INT DEFAULT 0 COMMENT '点赞数',
    collect_count INT DEFAULT 0 COMMENT '收藏数',
    comment_count INT DEFAULT 0 COMMENT '评论数',
    share_count INT DEFAULT 0 COMMENT '分享数',
    publish_time DATETIME COMMENT '发布时间',
    note_type VARCHAR(20) DEFAULT '图文' COMMENT '笔记类型',
    topic_id VARCHAR(50) COMMENT '话题ID',
    keyword VARCHAR(100) COMMENT '搜索关键词',
    quality_level ENUM('high', 'medium', 'potential') COMMENT '质量等级',
    crawl_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '抓取时间',
    INDEX idx_keyword (keyword),
    INDEX idx_publish_time (publish_time),
    INDEX idx_quality (quality_level),
    INDEX idx_like_count (like_count),
    INDEX idx_collect_count (collect_count)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='爆款内容表';

-- 2. 原创内容表
CREATE TABLE original_notes (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    original_note_id VARCHAR(50) COMMENT '源内容ID',
    title VARCHAR(500) NOT NULL COMMENT '标题',
    content TEXT NOT NULL COMMENT '正文内容',
    images JSON COMMENT '图片路径列表',
    tags JSON COMMENT '标签列表',
    title_style VARCHAR(20) COMMENT '标题风格',
    originality_score DECIMAL(5,2) COMMENT '原创度评分',
    generate_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '生成时间',
    status ENUM('pending', 'reviewed', 'published', 'rejected') DEFAULT 'pending' COMMENT '状态',
    publish_time DATETIME COMMENT '发布时间',
    note_id VARCHAR(50) COMMENT '发布后的笔记ID',
    like_count INT DEFAULT 0 COMMENT '发布后点赞数',
    collect_count INT DEFAULT 0 COMMENT '发布后收藏数',
    comment_count INT DEFAULT 0 COMMENT '发布后评论数',
    INDEX idx_status (status),
    INDEX idx_generate_time (generate_time),
    INDEX idx_originality (originality_score)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='原创内容表';

-- 3. Cookie池表
CREATE TABLE cookie_pool (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    cookie_value TEXT NOT NULL COMMENT 'Cookie字符串',
    status ENUM('active', 'expired', 'invalid') DEFAULT 'active' COMMENT '状态',
    last_check_time DATETIME COMMENT '最后检查时间',
    last_use_time DATETIME COMMENT '最后使用时间',
    use_count INT DEFAULT 0 COMMENT '使用次数',
    error_count INT DEFAULT 0 COMMENT '错误次数',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_status (status),
    INDEX idx_last_check (last_check_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='Cookie池表';

-- 4. 代理池表
CREATE TABLE proxy_pool (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    proxy_url VARCHAR(200) UNIQUE NOT NULL COMMENT '代理URL',
    proxy_type ENUM('http', 'https', 'socks5') DEFAULT 'http' COMMENT '代理类型',
    status ENUM('active', 'expired', 'invalid') DEFAULT 'active' COMMENT '状态',
    last_check_time DATETIME COMMENT '最后检查时间',
    last_use_time DATETIME COMMENT '最后使用时间',
    use_count INT DEFAULT 0 COMMENT '使用次数',
    success_rate DECIMAL(5,2) COMMENT '成功率',
    response_time INT COMMENT '响应时间(ms)',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_status (status),
    INDEX idx_success_rate (success_rate)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='代理池表';

-- 5. 发布任务表
CREATE TABLE publish_tasks (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    note_id INT NOT NULL COMMENT '原创内容ID',
    scheduled_time DATETIME COMMENT '计划发布时间',
    actual_publish_time DATETIME COMMENT '实际发布时间',
    status ENUM('pending', 'publishing', 'success', 'failed') DEFAULT 'pending' COMMENT '状态',
    error_message TEXT COMMENT '错误信息',
    retry_count INT DEFAULT 0 COMMENT '重试次数',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (note_id) REFERENCES original_notes(id),
    INDEX idx_status (status),
    INDEX idx_scheduled_time (scheduled_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='发布任务表';

-- 6. 数据统计表
CREATE TABLE statistics (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    stat_date DATE NOT NULL COMMENT '统计日期',
    crawl_count INT DEFAULT 0 COMMENT '抓取数量',
    hot_count INT DEFAULT 0 COMMENT '爆款数量',
    generate_count INT DEFAULT 0 COMMENT '生成数量',
    publish_count INT DEFAULT 0 COMMENT '发布数量',
    total_like INT DEFAULT 0 COMMENT '总点赞数',
    total_collect INT DEFAULT 0 COMMENT '总收藏数',
    total_comment INT DEFAULT 0 COMMENT '总评论数',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    UNIQUE KEY uk_date (stat_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='数据统计表';

-- 7. 关键词分析表
CREATE TABLE keyword_analysis (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    keyword VARCHAR(100) UNIQUE NOT NULL COMMENT '关键词',
    note_count INT DEFAULT 0 COMMENT '笔记数量',
    avg_like DECIMAL(10,2) COMMENT '平均点赞数',
    avg_collect DECIMAL(10,2) COMMENT '平均收藏数',
    avg_comment DECIMAL(10,2) COMMENT '平均评论数',
    hot_score DECIMAL(10,2) COMMENT '热度分数',
    last_update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最后更新时间',
    INDEX idx_hot_score (hot_score),
    INDEX idx_keyword (keyword)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='关键词分析表';

-- 8. 标签库表
CREATE TABLE tag_library (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    tag_name VARCHAR(50) UNIQUE NOT NULL COMMENT '标签名称',
    category VARCHAR(50) COMMENT '分类',
    usage_count INT DEFAULT 0 COMMENT '使用次数',
    avg_performance DECIMAL(5,2) COMMENT '平均表现',
    is_hot BOOLEAN DEFAULT FALSE COMMENT '是否热门标签',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_category (category),
    INDEX idx_usage_count (usage_count)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='标签库表';

-- 初始化标签数据
INSERT INTO tag_library (tag_name, category, is_hot) VALUES
('职场干货', '通用', TRUE),
('职场新人', '通用', TRUE),
('职场成长', '通用', TRUE),
('面试技巧', '面试', TRUE),
('职场穿搭', '穿搭', TRUE),
('办公技巧', '办公', TRUE),
('副业赚钱', '副业', TRUE),
('时间管理', '效率', TRUE),
('PPT制作', '办公', FALSE),
('Excel技巧', '办公', FALSE),
('职场沟通', '沟通', FALSE),
('办公效率', '效率', FALSE),
('职场情商', '软技能', FALSE),
('升职攻略', '职业发展', FALSE),
('涨薪技巧', '职业发展', FALSE);
