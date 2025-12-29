"""数据质量规则引擎"""

import logging
import json
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List

from src.models import QualityRule, CheckResult
from src.connectors import get_connector

logger = logging.getLogger(__name__)

class QualityEngine:
    """数据质量规则引擎"""
    
    def __init__(self):
        self.checkers = {
            'integrity': IntegrityChecker(),
            'accuracy': AccuracyChecker(),
            'consistency': ConsistencyChecker(),
            'uniqueness': UniquenessChecker(),
            'timeliness': TimelinessChecker()
        }
    
    def execute_rule(self, rule: QualityRule, session) -> CheckResult:
        """执行单个数据质量规则"""
        logger.info(f"执行规则: {rule.name} (类型: {rule.rule_type})")
        
        try:
            # 获取对应的检查器
            checker = self.checkers.get(rule.rule_type)
            if not checker:
                raise ValueError(f"未知的规则类型: {rule.rule_type}")
            
            # 解析规则定义
            rule_def = rule.rule_definition
            
            # 获取数据源连接
            connector = get_connector(rule.data_source_id, session)
            if not connector:
                raise ConnectionError(f"无法获取数据源连接 (ID: {rule.data_source_id})")
            
            # 执行检查
            result = checker.check(connector, rule.data_table_id, rule.column_name, rule_def, session)
            
            # 计算成功率
            total_records = result['total_records']
            passed_records = result['passed_records']
            failed_records = result['failed_records']
            success_rate = (passed_records / total_records * 100) if total_records > 0 else 100.0
            
            # 确定检查状态
            if failed_records == 0:
                status = 'passed'
            elif success_rate < 90:
                status = 'failed'
            else:
                status = 'warning'
            
            # 创建检查结果对象
            check_result = CheckResult(
                rule_id=rule.id,
                total_records=total_records,
                passed_records=passed_records,
                failed_records=failed_records,
                success_rate=round(success_rate, 2),
                status=status,
                details=json.dumps(result, ensure_ascii=False)
            )
            
            logger.info(f"规则执行完成: {rule.name} - 状态: {status}, 成功率: {success_rate:.2f}%")
            return check_result
            
        except Exception as e:
            logger.error(f"执行规则 {rule.name} 失败: {e}", exc_info=True)
            # 创建失败的检查结果
            check_result = CheckResult(
                rule_id=rule.id,
                total_records=0,
                passed_records=0,
                failed_records=0,
                success_rate=0.0,
                status='failed',
                details=json.dumps({'error': str(e)}, ensure_ascii=False)
            )
            return check_result
    
    def execute_all_rules(self, session) -> List[CheckResult]:
        """执行所有启用的规则"""
        logger.info("开始执行所有数据质量规则")
        
        # 获取所有启用的规则
        rules = session.query(QualityRule).filter_by(status=1).all()
        results = []
        
        for rule in rules:
            result = self.execute_rule(rule, session)
            results.append(result)
            session.add(result)
        
        session.commit()
        logger.info(f"所有规则执行完成，共 {len(results)} 个规则")
        return results

class BaseChecker(ABC):
    """数据质量检查器基类"""
    
    @abstractmethod
    def check(self, connector, data_table_id, column_name, rule_def, session) -> Dict[str, Any]:
        """执行检查
        
        Args:
            connector: 数据源连接器
            data_table_id: 数据表ID
            column_name: 列名
            rule_def: 规则定义
            session: 数据库会话
            
        Returns:
            Dict[str, Any]: 检查结果，包含total_records, passed_records, failed_records等信息
        """
        pass

class IntegrityChecker(BaseChecker):
    """完整性检查器"""
    
    def check(self, connector, data_table_id, column_name, rule_def, session) -> Dict[str, Any]:
        """执行完整性检查（检查缺失值）"""
        # 获取表信息
        table = session.query(DataTable).get(data_table_id)
        if not table:
            raise ValueError(f"表不存在 (ID: {data_table_id})")
        
        if column_name:
            # 列级完整性检查
            query = f"SELECT COUNT(*) as total, SUM(CASE WHEN `{column_name}` IS NULL OR `{column_name}` = '' THEN 1 ELSE 0 END) as null_count FROM `{table.table_name}`"
            result = connector.execute_query(query)
            
            total_records = result[0]['total']
            failed_records = result[0]['null_count']
            passed_records = total_records - failed_records
            
            return {
                'total_records': total_records,
                'passed_records': passed_records,
                'failed_records': failed_records,
                'rule_type': 'integrity',
                'column_name': column_name,
                'null_count': failed_records
            }
        else:
            # 表级完整性检查（如检查表是否为空）
            query = f"SELECT COUNT(*) as total FROM `{table.table_name}`"
            result = connector.execute_query(query)
            
            total_records = result[0]['total']
            
            if rule_def.get('check_empty', False):
                if total_records == 0:
                    return {
                        'total_records': total_records,
                        'passed_records': 0,
                        'failed_records': 1,
                        'rule_type': 'integrity',
                        'message': '表为空'
                    }
                else:
                    return {
                        'total_records': total_records,
                        'passed_records': 1,
                        'failed_records': 0,
                        'rule_type': 'integrity',
                        'message': '表不为空'
                    }
            
            return {
                'total_records': total_records,
                'passed_records': total_records,
                'failed_records': 0,
                'rule_type': 'integrity',
                'message': '表级完整性检查通过'
            }

class AccuracyChecker(BaseChecker):
    """准确性检查器"""
    
    def check(self, connector, data_table_id, column_name, rule_def, session) -> Dict[str, Any]:
        """执行准确性检查（检查数据是否在预期范围内或符合特定格式）"""
        # 获取表信息
        table = session.query(DataTable).get(data_table_id)
        if not table:
            raise ValueError(f"表不存在 (ID: {data_table_id})")
        
        if not column_name:
            raise ValueError("准确性检查需要指定列名")
        
        # 根据规则类型执行不同的检查
        check_type = rule_def.get('check_type', 'range')
        
        if check_type == 'range':
            # 范围检查
            min_value = rule_def.get('min_value')
            max_value = rule_def.get('max_value')
            
            conditions = []
            if min_value is not None:
                conditions.append(f"`{column_name}` >= {min_value}")
            if max_value is not None:
                conditions.append(f"`{column_name}` <= {max_value}")
            
            if not conditions:
                raise ValueError("范围检查需要指定min_value或max_value")
            
            where_clause = " AND ".join(conditions)
            query = f"SELECT COUNT(*) as total, SUM(CASE WHEN {where_clause} THEN 1 ELSE 0 END) as passed FROM `{table.table_name}`"
            result = connector.execute_query(query)
            
            total_records = result[0]['total']
            passed_records = result[0]['passed']
            failed_records = total_records - passed_records
            
            return {
                'total_records': total_records,
                'passed_records': passed_records,
                'failed_records': failed_records,
                'rule_type': 'accuracy',
                'check_type': 'range',
                'min_value': min_value,
                'max_value': max_value
            }
            
        elif check_type == 'format':
            # 格式检查（使用正则表达式）
            pattern = rule_def.get('pattern')
            if not pattern:
                raise ValueError("格式检查需要指定pattern")
            
            query = f"SELECT COUNT(*) as total, SUM(CASE WHEN `{column_name}` REGEXP '{pattern}' THEN 1 ELSE 0 END) as passed FROM `{table.table_name}`"
            result = connector.execute_query(query)
            
            total_records = result[0]['total']
            passed_records = result[0]['passed']
            failed_records = total_records - passed_records
            
            return {
                'total_records': total_records,
                'passed_records': passed_records,
                'failed_records': failed_records,
                'rule_type': 'accuracy',
                'check_type': 'format',
                'pattern': pattern
            }
            
        else:
            raise ValueError(f"未知的准确性检查类型: {check_type}")

class UniquenessChecker(BaseChecker):
    """唯一性检查器"""
    
    def check(self, connector, data_table_id, column_name, rule_def, session) -> Dict[str, Any]:
        """执行唯一性检查"""
        # 获取表信息
        table = session.query(DataTable).get(data_table_id)
        if not table:
            raise ValueError(f"表不存在 (ID: {data_table_id})")
        
        if not column_name:
            raise ValueError("唯一性检查需要指定列名")
        
        # 执行唯一性检查
        query = f"SELECT COUNT(*) as total, COUNT(DISTINCT `{column_name}`) as unique_count FROM `{table.table_name}`"
        result = connector.execute_query(query)
        
        total_records = result[0]['total']
        unique_count = result[0]['unique_count']
        
        if total_records == 0:
            return {
                'total_records': total_records,
                'passed_records': 0,
                'failed_records': 0,
                'rule_type': 'uniqueness',
                'column_name': column_name
            }
        
        # 计算重复记录数
        duplicate_count = total_records - unique_count
        
        # 如果启用了详细检查，获取重复值示例
        duplicate_values = []
        if rule_def.get('show_duplicates', False) and duplicate_count > 0:
            duplicate_query = f"SELECT `{column_name}`, COUNT(*) as count FROM `{table.table_name}` GROUP BY `{column_name}` HAVING count > 1 LIMIT 10"
            duplicate_result = connector.execute_query(duplicate_query)
            duplicate_values = [{'value': row[column_name], 'count': row['count']} for row in duplicate_result]
        
        return {
            'total_records': total_records,
            'passed_records': unique_count,
            'failed_records': duplicate_count,
            'rule_type': 'uniqueness',
            'column_name': column_name,
            'duplicate_values': duplicate_values
        }

class TimelinessChecker(BaseChecker):
    """及时性检查器"""
    
    def check(self, connector, data_table_id, column_name, rule_def, session) -> Dict[str, Any]:
        """执行及时性检查（检查数据是否及时更新）"""
        # 获取表信息
        table = session.query(DataTable).get(data_table_id)
        if not table:
            raise ValueError(f"表不存在 (ID: {data_table_id})")
        
        if not column_name:
            raise ValueError("及时性检查需要指定时间列名")
        
        # 获取最后更新时间
        query = f"SELECT MAX(`{column_name}`) as last_update_time, COUNT(*) as total FROM `{table.table_name}`"
        result = connector.execute_query(query)
        
        total_records = result[0]['total']
        last_update_time = result[0]['last_update_time']
        
        if not last_update_time:
            return {
                'total_records': total_records,
                'passed_records': 0,
                'failed_records': total_records if total_records > 0 else 1,
                'rule_type': 'timeliness',
                'column_name': column_name,
                'last_update_time': None,
                'message': '没有有效的时间戳'
            }
        
        # 计算时间差（假设使用的是MySQL的TIMESTAMPDIFF函数）
        time_threshold = rule_def.get('time_threshold', 24)  # 默认24小时
        time_unit = rule_def.get('time_unit', 'HOUR')  # 时间单位
        
        query = f"SELECT TIMESTAMPDIFF({time_unit}, '{last_update_time}', NOW()) as time_diff"
        time_result = connector.execute_query(query)
        time_diff = time_result[0]['time_diff']
        
        # 检查是否在阈值范围内
        if time_diff <= time_threshold:
            passed_records = 1
            failed_records = 0
        else:
            passed_records = 0
            failed_records = 1
        
        return {
            'total_records': 1,  # 及时性检查主要关注最后更新时间
            'passed_records': passed_records,
            'failed_records': failed_records,
            'rule_type': 'timeliness',
            'column_name': column_name,
            'last_update_time': str(last_update_time),
            'time_diff': time_diff,
            'time_threshold': time_threshold,
            'time_unit': time_unit
        }

class ConsistencyChecker(BaseChecker):
    """一致性检查器"""
    
    def check(self, connector, data_table_id, column_name, rule_def, session) -> Dict[str, Any]:
        """执行一致性检查（检查跨表数据一致性）"""
        # 获取表信息
        table = session.query(DataTable).get(data_table_id)
        if not table:
            raise ValueError(f"表不存在 (ID: {data_table_id})")
        
        # 一致性检查主要是跨表检查，需要定义参照表和列
        ref_table = rule_def.get('reference_table')
        ref_column = rule_def.get('reference_column')
        
        if not ref_table or not ref_column:
            raise ValueError("一致性检查需要指定reference_table和reference_column")
        
        if not column_name:
            raise ValueError("一致性检查需要指定当前表的列名")
        
        # 执行一致性检查（检查当前表中的值是否都存在于参照表中）
        query = f"""
        SELECT 
            COUNT(*) as total,
            SUM(CASE WHEN r.{ref_column} IS NOT NULL THEN 1 ELSE 0 END) as passed
        FROM `{table.table_name}` t
        LEFT JOIN `{ref_table}` r ON t.{column_name} = r.{ref_column}
        """
        result = connector.execute_query(query)
        
        total_records = result[0]['total']
        passed_records = result[0]['passed']
        failed_records = total_records - passed_records
        
        # 如果启用了详细检查，获取不一致的值示例
        inconsistent_values = []
        if rule_def.get('show_inconsistent', False) and failed_records > 0:
            inconsistent_query = f"""
            SELECT t.{column_name} as value, COUNT(*) as count
            FROM `{table.table_name}` t
            LEFT JOIN `{ref_table}` r ON t.{column_name} = r.{ref_column}
            WHERE r.{ref_column} IS NULL
            GROUP BY t.{column_name}
            LIMIT 10
            """
            inconsistent_result = connector.execute_query(inconsistent_query)
            inconsistent_values = [{'value': row['value'], 'count': row['count']} for row in inconsistent_result]
        
        return {
            'total_records': total_records,
            'passed_records': passed_records,
            'failed_records': failed_records,
            'rule_type': 'consistency',
            'column_name': column_name,
            'reference_table': ref_table,
            'reference_column': ref_column,
            'inconsistent_values': inconsistent_values
        }

# 导入缺失的DataTable类
from src.models import DataTable