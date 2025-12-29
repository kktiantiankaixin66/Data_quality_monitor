-- 数据质量监控平台数据库表结构

-- 创建数据库
CREATE DATABASE IF NOT EXISTS data_quality_db DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE data_quality_db;

-- 数据源表
drop table if exists data_sources;
CREATE TABLE data_sources (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL UNIQUE COMMENT '数据源名称',
    type VARCHAR(50) NOT NULL COMMENT '数据源类型(MySQL/PostgreSQL/SQLite)',
    host VARCHAR(100) COMMENT '数据库主机',
    port INT COMMENT '数据库端口',
    database_name VARCHAR(100) COMMENT '数据库名称',
    username VARCHAR(100) COMMENT '用户名',
    password VARCHAR(200) COMMENT '密码',
    connection_string TEXT COMMENT '连接字符串',
    status TINYINT DEFAULT 1 COMMENT '状态(1:启用,0:禁用)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) COMMENT '数据源配置表';

-- 数据表信息表
drop table if exists data_tables;
CREATE TABLE data_tables (
    id INT PRIMARY KEY AUTO_INCREMENT,
    data_source_id INT NOT NULL COMMENT '数据源ID',
    schema_name VARCHAR(100) COMMENT '模式名称',
    table_name VARCHAR(100) NOT NULL COMMENT '表名',
    description TEXT COMMENT '表描述',
    status TINYINT DEFAULT 1 COMMENT '状态(1:启用,0:禁用)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (data_source_id) REFERENCES data_sources(id) ON DELETE CASCADE
) COMMENT '被监控的数据表信息';

-- 数据质量规则表
drop table if exists quality_rules;
CREATE TABLE quality_rules (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL COMMENT '规则名称',
    rule_type VARCHAR(50) NOT NULL COMMENT '规则类型(integrity/accuracy/consistency/uniqueness/timeliness)',
    data_table_id INT NOT NULL COMMENT '数据表ID',
    column_name VARCHAR(100) COMMENT '列名(为空时表示表级规则)',
    rule_definition JSON NOT NULL COMMENT '规则定义(JSON格式)',
    priority TINYINT DEFAULT 2 COMMENT '优先级(1:高,2:中,3:低)',
    status TINYINT DEFAULT 1 COMMENT '状态(1:启用,0:禁用)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (data_table_id) REFERENCES data_tables(id) ON DELETE CASCADE
) COMMENT '数据质量规则定义';

-- 检查结果表
drop table if exists check_results;
CREATE TABLE check_results (
    id INT PRIMARY KEY AUTO_INCREMENT,
    rule_id INT NOT NULL COMMENT '规则ID',
    check_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '检查时间',
    total_records BIGINT NOT NULL COMMENT '总记录数',
    passed_records BIGINT NOT NULL COMMENT '通过记录数',
    failed_records BIGINT NOT NULL COMMENT '失败记录数',
    success_rate DECIMAL(5,2) NOT NULL COMMENT '成功率(%)',
    status VARCHAR(20) NOT NULL COMMENT '检查状态(passed/failed/warning)',
    details JSON COMMENT '详细结果(JSON格式)',
    FOREIGN KEY (rule_id) REFERENCES quality_rules(id) ON DELETE CASCADE
) COMMENT '数据质量检查结果';

-- 数据质量告警表
drop table if exists quality_alerts;
CREATE TABLE quality_alerts (
    id INT PRIMARY KEY AUTO_INCREMENT,
    check_result_id INT NOT NULL COMMENT '检查结果ID',
    alert_level VARCHAR(20) NOT NULL COMMENT '告警级别(critical/warning/info)',
    alert_message TEXT NOT NULL COMMENT '告警消息',
    status VARCHAR(20) DEFAULT 'unprocessed' COMMENT '告警状态(unprocessed/processed/ignored)',
    processed_by VARCHAR(100) COMMENT '处理人',
    processed_at TIMESTAMP NULL COMMENT '处理时间',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (check_result_id) REFERENCES check_results(id) ON DELETE CASCADE
) COMMENT '数据质量告警信息';

-- 数据质量统计汇总表
drop table if exists quality_summary;
CREATE TABLE quality_summary (
    id INT PRIMARY KEY AUTO_INCREMENT,
    data_source_id INT NOT NULL COMMENT '数据源ID',
    check_date DATE NOT NULL COMMENT '检查日期',
    total_rules INT NOT NULL COMMENT '总规则数',
    passed_rules INT NOT NULL COMMENT '通过规则数',
    failed_rules INT NOT NULL COMMENT '失败规则数',
    overall_score DECIMAL(5,2) NOT NULL COMMENT '总体得分(%)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (data_source_id) REFERENCES data_sources(id) ON DELETE CASCADE,
    UNIQUE KEY idx_data_source_date (data_source_id, check_date)
) COMMENT '数据质量统计汇总';