"""数据源连接器模块"""

import logging
import pymysql
import json
from typing import Dict, Any, List, Optional
from abc import ABC, abstractmethod

from src.models import DataSource, DataTable

logger = logging.getLogger(__name__)

class BaseConnector(ABC):
    """数据源连接器基类"""
    
    @abstractmethod
    def connect(self) -> None:
        """建立连接"""
        pass
    
    @abstractmethod
    def disconnect(self) -> None:
        """断开连接"""
        pass
    
    @abstractmethod
    def execute_query(self, query: str) -> List[Dict[str, Any]]:
        """执行查询并返回结果
        
        Args:
            query: SQL查询语句
            
        Returns:
            List[Dict[str, Any]]: 查询结果列表，每个元素是一个字典
        """
        pass
    
    @abstractmethod
    def execute_update(self, query: str) -> int:
        """执行更新操作（INSERT/UPDATE/DELETE）
        
        Args:
            query: SQL语句
            
        Returns:
            int: 受影响的行数
        """
        pass
    
    def __enter__(self):
        """进入上下文管理器"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """退出上下文管理器"""
        self.disconnect()

class MySQLConnector(BaseConnector):
    """MySQL数据源连接器"""
    
    def __init__(self, host: str, port: int, database: str, username: str, password: str):
        self.host = host
        self.port = port
        self.database = database
        self.username = username
        self.password = password
        self.connection = None
        self.cursor = None
    
    def connect(self) -> None:
        """建立MySQL连接"""
        try:
            self.connection = pymysql.connect(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.username,
                password=self.password,
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )
            self.cursor = self.connection.cursor()
            logger.info(f"成功连接到MySQL数据库: {self.host}:{self.port}/{self.database}")
        except Exception as e:
            logger.error(f"连接MySQL数据库失败: {e}")
            raise
    
    def disconnect(self) -> None:
        """断开MySQL连接"""
        try:
            if self.cursor:
                self.cursor.close()
            if self.connection:
                self.connection.close()
            logger.info("MySQL连接已断开")
        except Exception as e:
            logger.error(f"断开MySQL连接失败: {e}")
    
    def execute_query(self, query: str) -> List[Dict[str, Any]]:
        """执行MySQL查询"""
        try:
            self.cursor.execute(query)
            result = self.cursor.fetchall()
            logger.info(f"执行查询成功: {query[:100]}... 返回 {len(result)} 条记录")
            return result
        except Exception as e:
            logger.error(f"执行查询失败: {query[:100]}... 错误: {e}")
            raise
    
    def execute_update(self, query: str) -> int:
        """执行MySQL更新操作"""
        try:
            rows_affected = self.cursor.execute(query)
            self.connection.commit()
            logger.info(f"执行更新成功: {query[:100]}... 影响 {rows_affected} 行")
            return rows_affected
        except Exception as e:
            self.connection.rollback()
            logger.error(f"执行更新失败: {query[:100]}... 错误: {e}")
            raise

def get_connector(data_source_id: int, session) -> Optional[BaseConnector]:
    """根据数据源ID获取对应的连接器
    
    Args:
        data_source_id: 数据源ID
        session: 数据库会话
        
    Returns:
        Optional[BaseConnector]: 数据源连接器实例，如果找不到则返回None
    """
    # 获取数据源配置
    data_source = session.query(DataSource).get(data_source_id)
    if not data_source:
        logger.error(f"数据源不存在 (ID: {data_source_id})")
        return None
    
    if data_source.status != 1:
        logger.error(f"数据源已禁用 (ID: {data_source_id})")
        return None
    
    # 根据数据源类型创建对应的连接器
    if data_source.type == 'MySQL':
        connector = MySQLConnector(
            host=data_source.host,
            port=data_source.port,
            database=data_source.database_name,
            username=data_source.username,
            password=data_source.password
        )
        
        try:
            connector.connect()
            return connector
        except Exception as e:
            logger.error(f"创建MySQL连接器失败: {e}")
            return None
    
    # TODO: 添加其他类型数据源的支持
    logger.error(f"不支持的数据源类型: {data_source.type}")
    return None

# 定义数据源类型常量
DATA_SOURCE_TYPES = {
    'MySQL': 'MySQL',
    'PostgreSQL': 'PostgreSQL',
    'SQLite': 'SQLite'
}
