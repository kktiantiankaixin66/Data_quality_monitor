"""数据连接管理功能"""

import logging
from typing import Dict, Any, List, Optional

from src.connectors import get_connector, DATA_SOURCE_TYPES
from src.models import DataSource, DataTable
from src.utils.database import get_db_session

logger = logging.getLogger(__name__)

class ConnectionManager:
    """数据连接管理器"""
    
    def __init__(self):
        pass
    
    @staticmethod
    def test_connection(data_source_id: int) -> Dict[str, Any]:
        """测试数据源连接
        
        Args:
            data_source_id: 数据源ID
            
        Returns:
            Dict[str, Any]: 测试结果，包含success和message字段
        """
        session = get_db_session()
        try:
            # 获取数据源
            data_source = session.query(DataSource).get(data_source_id)
            if not data_source:
                return {
                    'success': False,
                    'message': f'数据源不存在 (ID: {data_source_id})'
                }
            
            # 获取连接器
            connector = get_connector(data_source_id, session)
            if connector:
                connector.disconnect()  # 测试成功后断开连接
                return {
                    'success': True,
                    'message': f'成功连接到数据源: {data_source.name}'
                }
            else:
                return {
                    'success': False,
                    'message': f'无法连接到数据源: {data_source.name}'
                }
                
        except Exception as e:
            logger.error(f"测试数据源连接失败: {e}")
            return {
                'success': False,
                'message': f'连接测试失败: {str(e)}'
            }
        finally:
            session.close()
    
    @staticmethod
    def test_new_connection(data_source_info: Dict[str, Any]) -> Dict[str, Any]:
        """测试新的数据源连接（未保存到数据库）
        
        Args:
            data_source_info: 数据源信息，包含type, host, port, database_name, username, password等字段
            
        Returns:
            Dict[str, Any]: 测试结果，包含success和message字段
        """
        from src.connectors import MySQLConnector
        
        try:
            data_source_type = data_source_info.get('type')
            
            if data_source_type == 'MySQL':
                # 创建MySQL连接器
                connector = MySQLConnector(
                    host=data_source_info.get('host'),
                    port=data_source_info.get('port'),
                    database=data_source_info.get('database_name'),
                    username=data_source_info.get('username'),
                    password=data_source_info.get('password')
                )
                
                connector.connect()
                connector.disconnect()
                
                return {
                    'success': True,
                    'message': '连接测试成功'
                }
            else:
                return {
                    'success': False,
                    'message': f'不支持的数据源类型: {data_source_type}'
                }
                
        except Exception as e:
            logger.error(f"测试新数据源连接失败: {e}")
            return {
                'success': False,
                'message': f'连接测试失败: {str(e)}'
            }
    
    @staticmethod
    def get_tables(data_source_id: int) -> List[Dict[str, Any]]:
        """获取数据源中的所有表
        
        Args:
            data_source_id: 数据源ID
            
        Returns:
            List[Dict[str, Any]]: 表列表，每个元素包含表名和表类型
        """
        session = get_db_session()
        try:
            # 获取数据源
            data_source = session.query(DataSource).get(data_source_id)
            if not data_source:
                raise ValueError(f'数据源不存在 (ID: {data_source_id})')
            
            # 获取连接器
            connector = get_connector(data_source_id, session)
            if not connector:
                raise ConnectionError(f'无法连接到数据源: {data_source.name}')
            
            tables = []
            
            if data_source.type == 'MySQL':
                # MySQL获取表列表
                query = """
                SELECT 
                    table_name, 
                    table_type 
                FROM information_schema.tables 
                WHERE table_schema = %s
                ORDER BY table_name
                """
                connector.cursor.execute(query, (data_source.database_name,))
                results = connector.cursor.fetchall()
                
                tables = [
                    {
                        'table_name': row['table_name'],
                        'table_type': row['table_type']
                    }
                    for row in results
                ]
            
            connector.disconnect()
            return tables
            
        except Exception as e:
            logger.error(f"获取表列表失败: {e}")
            raise
        finally:
            session.close()
    
    @staticmethod
    def get_columns(data_source_id: int, table_name: str) -> List[Dict[str, Any]]:
        """获取表的所有列信息
        
        Args:
            data_source_id: 数据源ID
            table_name: 表名
            
        Returns:
            List[Dict[str, Any]]: 列列表，每个元素包含列名、数据类型、是否可为空等信息
        """
        session = get_db_session()
        try:
            # 获取数据源
            data_source = session.query(DataSource).get(data_source_id)
            if not data_source:
                raise ValueError(f'数据源不存在 (ID: {data_source_id})')
            
            # 获取连接器
            connector = get_connector(data_source_id, session)
            if not connector:
                raise ConnectionError(f'无法连接到数据源: {data_source.name}')
            
            columns = []
            
            if data_source.type == 'MySQL':
                # MySQL获取列信息
                query = """
                SELECT 
                    column_name,
                    data_type,
                    column_type,
                    is_nullable,
                    column_default,
                    column_comment
                FROM information_schema.columns 
                WHERE table_schema = %s AND table_name = %s
                ORDER BY ordinal_position
                """
                connector.cursor.execute(query, (data_source.database_name, table_name))
                results = connector.cursor.fetchall()
                
                columns = [
                    {
                        'column_name': row['column_name'],
                        'data_type': row['data_type'],
                        'column_type': row['column_type'],
                        'is_nullable': row['is_nullable'],
                        'column_default': row['column_default'],
                        'column_comment': row['column_comment']
                    }
                    for row in results
                ]
            
            connector.disconnect()
            return columns
            
        except Exception as e:
            logger.error(f"获取列信息失败: {e}")
            raise
        finally:
            session.close()
    
    @staticmethod
    def refresh_tables(data_source_id: int) -> Dict[str, Any]:
        """刷新数据源的表列表（同步到数据库）
        
        Args:
            data_source_id: 数据源ID
            
        Returns:
            Dict[str, Any]: 刷新结果，包含success, message, added, updated, removed字段
        """
        session = get_db_session()
        try:
            # 获取数据源
            data_source = session.query(DataSource).get(data_source_id)
            if not data_source:
                raise ValueError(f'数据源不存在 (ID: {data_source_id})')
            
            # 获取数据源中的实际表列表
            tables_in_source = ConnectionManager.get_tables(data_source_id)
            table_names_in_source = {t['table_name'] for t in tables_in_source}
            
            # 获取数据库中已保存的表列表
            tables_in_db = session.query(DataTable).filter_by(data_source_id=data_source_id).all()
            table_names_in_db = {t.table_name for t in tables_in_db}
            
            # 计算需要添加、更新和删除的表
            tables_to_add = table_names_in_source - table_names_in_db
            tables_to_update = table_names_in_source & table_names_in_db
            tables_to_remove = table_names_in_db - table_names_in_source
            
            # 添加新表
            for table_name in tables_to_add:
                table_info = next(t for t in tables_in_source if t['table_name'] == table_name)
                new_table = DataTable(
                    data_source_id=data_source_id,
                    table_name=table_name,
                    table_type=table_info['table_type'],
                    description=f'来自数据源 {data_source.name} 的表 {table_name}'
                )
                session.add(new_table)
            
            # 更新现有表（可以根据需要更新表信息）
            for table_name in tables_to_update:
                pass  # 目前只需要同步表名，没有其他需要更新的信息
            
            # 删除不存在的表
            for table_name in tables_to_remove:
                table = session.query(DataTable).filter_by(
                    data_source_id=data_source_id,
                    table_name=table_name
                ).first()
                if table:
                    session.delete(table)
            
            session.commit()
            
            return {
                'success': True,
                'message': f'表列表刷新完成',
                'added': len(tables_to_add),
                'updated': len(tables_to_update),
                'removed': len(tables_to_remove)
            }
            
        except Exception as e:
            session.rollback()
            logger.error(f"刷新表列表失败: {e}")
            return {
                'success': False,
                'message': f'表列表刷新失败: {str(e)}'
            }
        finally:
            session.close()
    
    @staticmethod
    def get_supported_data_source_types() -> List[str]:
        """获取支持的数据源类型列表
        
        Returns:
            List[str]: 支持的数据源类型列表
        """
        return list(DATA_SOURCE_TYPES.keys())
