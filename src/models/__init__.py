"""数据质量监控平台数据模型"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, JSON, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class DataSource(Base):
    """数据源模型"""
    __tablename__ = 'data_sources'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True, comment='数据源名称')
    type = Column(String(50), nullable=False, comment='数据源类型(MySQL/PostgreSQL/SQLite)')
    host = Column(String(100), comment='数据库主机')
    port = Column(Integer, comment='数据库端口')
    database_name = Column(String(100), comment='数据库名称')
    username = Column(String(100), comment='用户名')
    password = Column(String(200), comment='密码')
    connection_string = Column(Text, comment='连接字符串')
    status = Column(Integer, default=1, comment='状态(1:启用,0:禁用)')
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

class DataTable(Base):
    """数据表信息模型"""
    __tablename__ = 'data_tables'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    data_source_id = Column(Integer, ForeignKey('data_sources.id', ondelete='CASCADE'), nullable=False, comment='数据源ID')
    schema_name = Column(String(100), comment='模式名称')
    table_name = Column(String(100), nullable=False, comment='表名')
    description = Column(Text, comment='表描述')
    status = Column(Integer, default=1, comment='状态(1:启用,0:禁用)')
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

class QualityRule(Base):
    """数据质量规则模型"""
    __tablename__ = 'quality_rules'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment='规则名称')
    rule_type = Column(String(50), nullable=False, comment='规则类型(integrity/accuracy/consistency/uniqueness/timeliness)')
    data_table_id = Column(Integer, ForeignKey('data_tables.id', ondelete='CASCADE'), nullable=False, comment='数据表ID')
    column_name = Column(String(100), comment='列名(为空时表示表级规则)')
    rule_definition = Column(JSON, nullable=False, comment='规则定义(JSON格式)')
    priority = Column(Integer, default=2, comment='优先级(1:高,2:中,3:低)')
    status = Column(Integer, default=1, comment='状态(1:启用,0:禁用)')
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

class CheckResult(Base):
    """检查结果模型"""
    __tablename__ = 'check_results'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    rule_id = Column(Integer, ForeignKey('quality_rules.id', ondelete='CASCADE'), nullable=False, comment='规则ID')
    check_time = Column(DateTime, default=func.now(), comment='检查时间')
    total_records = Column(Integer, nullable=False, comment='总记录数')
    passed_records = Column(Integer, nullable=False, comment='通过记录数')
    failed_records = Column(Integer, nullable=False, comment='失败记录数')
    success_rate = Column(Float, nullable=False, comment='成功率(%)')
    status = Column(String(20), nullable=False, comment='检查状态(passed/failed/warning)')
    details = Column(JSON, comment='详细结果(JSON格式)')

class QualityAlert(Base):
    """数据质量告警模型"""
    __tablename__ = 'quality_alerts'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    check_result_id = Column(Integer, ForeignKey('check_results.id', ondelete='CASCADE'), nullable=False, comment='检查结果ID')
    alert_level = Column(String(20), nullable=False, comment='告警级别(critical/warning/info)')
    alert_message = Column(Text, nullable=False, comment='告警消息')
    status = Column(String(20), default='unprocessed', comment='告警状态(unprocessed/processed/ignored)')
    processed_by = Column(String(100), comment='处理人')
    processed_at = Column(DateTime, nullable=True, comment='处理时间')
    created_at = Column(DateTime, default=func.now())

class QualitySummary(Base):
    """数据质量统计汇总模型"""
    __tablename__ = 'quality_summary'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    data_source_id = Column(Integer, ForeignKey('data_sources.id', ondelete='CASCADE'), nullable=False, comment='数据源ID')
    check_date = Column(String(10), nullable=False, comment='检查日期(YYYY-MM-DD)')
    total_rules = Column(Integer, nullable=False, comment='总规则数')
    passed_rules = Column(Integer, nullable=False, comment='通过规则数')
    failed_rules = Column(Integer, nullable=False, comment='失败规则数')
    overall_score = Column(Float, nullable=False, comment='总体得分(%)')
    created_at = Column(DateTime, default=func.now())
    
    # 添加联合唯一约束
    __table_args__ = (UniqueConstraint('data_source_id', 'check_date', name='_data_source_date_uc'),)