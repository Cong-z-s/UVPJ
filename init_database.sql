-- init_database.sql
-- 时空感知推荐系统数据库初始化脚本

-- init_database_correct.sql
-- MySQL 8.4 完全兼容版本

-- init_database_final.sql
-- 最终修复版：所有SPATIAL索引的列都设置为NOT NULL

-- 1. 创建数据库
CREATE DATABASE IF NOT EXISTS recommender_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

-- 2. 使用数据库
USE recommender_db;

-- 3. 删除现有表（如果存在）
DROP TABLE IF EXISTS user_poi_interactions;
DROP TABLE IF EXISTS user_realtime_status;
DROP TABLE IF EXISTS spatiotemporal_hotspots;
DROP TABLE IF EXISTS pois;
DROP TABLE IF EXISTS users;

-- 4. 创建用户表（修复：SPATIAL列设置为NOT NULL）
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    age INT,
    gender ENUM('M', 'F', 'O'),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    avg_spending DECIMAL(10,2) DEFAULT 0.00,
    preferred_categories JSON,
    -- 修复：设置为NOT NULL，并提供默认值
    home_location POINT SRID 4326 NOT NULL DEFAULT (ST_GeomFromText('POINT(0 0)')),
    work_location POINT SRID 4326 NOT NULL DEFAULT (ST_GeomFromText('POINT(0 0)')),
    profile JSON,

    -- 现在可以创建SPATIAL索引了
    SPATIAL INDEX idx_home_location (home_location),
    SPATIAL INDEX idx_work_location (work_location),

    INDEX idx_username (username),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. 创建POI表（location已经是NOT NULL）
CREATE TABLE pois (
    poi_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    subcategory VARCHAR(50),
    location POINT SRID 4326 NOT NULL,
    address VARCHAR(255),
    city VARCHAR(50),
    price_level INT DEFAULT 2,
    rating DECIMAL(3,2) DEFAULT 0.0,
    popularity_score FLOAT DEFAULT 0.0,
    opening_hours JSON,
    features JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    SPATIAL INDEX idx_location (location),
    INDEX idx_category (category),
    INDEX idx_city (city),
    INDEX idx_rating (rating DESC),
    INDEX idx_popularity (popularity_score DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6. 创建用户-POI交互表（修复：location可以为NULL时不加SPATIAL索引）
CREATE TABLE user_poi_interactions (
    interaction_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    poi_id INT NOT NULL,
    interaction_type ENUM('view', 'click', 'purchase', 'collect', 'share') NOT NULL,
    interaction_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    -- 注意：location可以为NULL，所以不加SPATIAL索引
    location POINT SRID 4326,
    hour_of_day INT,
    day_of_week INT,
    duration_seconds INT,
    weather VARCHAR(20),
    device_type VARCHAR(20),
    session_id VARCHAR(50),

    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (poi_id) REFERENCES pois(poi_id) ON DELETE CASCADE,

    -- 只加普通索引，不加SPATIAL索引（因为location可为NULL）
    INDEX idx_user_time (user_id, interaction_time DESC),
    INDEX idx_poi_time (poi_id, interaction_time DESC),
    INDEX idx_type_time (interaction_type, interaction_time),
    INDEX idx_hour (hour_of_day),
    INDEX idx_day (day_of_week)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 7. 显示结果
SHOW TABLES;

-- 8. 显示表结构
DESCRIBE users;
DESCRIBE pois;
DESCRIBE user_poi_interactions;

-- 9. 测试数据
SELECT '✅ 数据库创建成功！' as message;