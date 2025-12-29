"""质量规则管理路由"""

from flask import Blueprint, request, jsonify
import json

from src.utils.database import get_db_session
from src.models import QualityRule
from src.engine.quality_engine import QualityEngine

# 创建蓝图
bp = Blueprint('quality_rule', __name__)

@bp.route('/', methods=['GET'])
def get_quality_rules():
    """获取所有质量规则"""
    session = get_db_session()
    try:
        rules = session.query(QualityRule).all()
        result = []
        for rule in rules:
            # 解析规则定义
            rule_def = json.loads(rule.rule_definition) if rule.rule_definition else {}
            
            result.append({
                'id': rule.id,
                'name': rule.name,
                'rule_type': rule.rule_type,
                'data_source_id': rule.data_source_id,
                'data_table_id': rule.data_table_id,
                'column_name': rule.column_name,
                'rule_definition': rule_def,
                'threshold': rule.threshold,
                'status': rule.status,
                'description': rule.description,
                'created_at': rule.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': rule.updated_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@bp.route('/<int:id>', methods=['GET'])
def get_quality_rule(id):
    """获取单个质量规则"""
    session = get_db_session()
    try:
        rule = session.query(QualityRule).get(id)
        if not rule:
            return jsonify({'error': '规则不存在'}), 404
        
        # 解析规则定义
        rule_def = json.loads(rule.rule_definition) if rule.rule_definition else {}
        
        return jsonify({
            'id': rule.id,
            'name': rule.name,
            'rule_type': rule.rule_type,
            'data_source_id': rule.data_source_id,
            'data_table_id': rule.data_table_id,
            'column_name': rule.column_name,
            'rule_definition': rule_def,
            'threshold': rule.threshold,
            'status': rule.status,
            'description': rule.description,
            'created_at': rule.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': rule.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@bp.route('/', methods=['POST'])
def create_quality_rule():
    """创建质量规则"""
    session = get_db_session()
    try:
        data = request.get_json()
        
        # 转换规则定义为JSON字符串
        rule_def = json.dumps(data['rule_definition'], ensure_ascii=False)
        
        rule = QualityRule(
            name=data['name'],
            rule_type=data['rule_type'],
            data_source_id=data['data_source_id'],
            data_table_id=data['data_table_id'],
            column_name=data.get('column_name'),
            rule_definition=rule_def,
            threshold=data.get('threshold', 0),
            status=data.get('status', 1),
            description=data.get('description', '')
        )
        
        session.add(rule)
        session.commit()
        
        return jsonify({'id': rule.id, 'message': '规则创建成功'}), 201
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@bp.route('/<int:id>', methods=['PUT'])
def update_quality_rule(id):
    """更新质量规则"""
    session = get_db_session()
    try:
        rule = session.query(QualityRule).get(id)
        if not rule:
            return jsonify({'error': '规则不存在'}), 404
        
        data = request.get_json()
        
        rule.name = data.get('name', rule.name)
        rule.rule_type = data.get('rule_type', rule.rule_type)
        rule.data_source_id = data.get('data_source_id', rule.data_source_id)
        rule.data_table_id = data.get('data_table_id', rule.data_table_id)
        rule.column_name = data.get('column_name', rule.column_name)
        
        if 'rule_definition' in data:
            rule.rule_definition = json.dumps(data['rule_definition'], ensure_ascii=False)
            
        rule.threshold = data.get('threshold', rule.threshold)
        rule.status = data.get('status', rule.status)
        rule.description = data.get('description', rule.description)
        
        session.commit()
        
        return jsonify({'message': '规则更新成功'})
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@bp.route('/<int:id>', methods=['DELETE'])
def delete_quality_rule(id):
    """删除质量规则"""
    session = get_db_session()
    try:
        rule = session.query(QualityRule).get(id)
        if not rule:
            return jsonify({'error': '规则不存在'}), 404
        
        session.delete(rule)
        session.commit()
        
        return jsonify({'message': '规则删除成功'})
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@bp.route('/execute/<int:id>', methods=['POST'])
def execute_quality_rule(id):
    """执行单个质量规则"""
    session = get_db_session()
    try:
        # 获取规则
        rule = session.query(QualityRule).get(id)
        if not rule:
            return jsonify({'error': '规则不存在'}), 404
        
        if rule.status != 1:
            return jsonify({'error': '规则已禁用'}), 400
        
        # 创建质量引擎实例
        engine = QualityEngine()
        
        # 执行规则
        result = engine.execute_rule(rule, session)
        
        # 解析检查结果详情
        details = json.loads(result.details) if result.details else {}
        
        return jsonify({
            'check_result_id': result.id,
            'rule_id': result.rule_id,
            'status': result.status,
            'total_records': result.total_records,
            'passed_records': result.passed_records,
            'failed_records': result.failed_records,
            'success_rate': result.success_rate,
            'details': details,
            'checked_at': result.checked_at.strftime('%Y-%m-%d %H:%M:%S')
        }), 201
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@bp.route('/execute_all', methods=['POST'])
def execute_all_quality_rules():
    """执行所有启用的质量规则"""
    session = get_db_session()
    try:
        # 创建质量引擎实例
        engine = QualityEngine()
        
        # 执行所有规则
        results = engine.execute_all_rules(session)
        
        # 统计结果
        result_summary = {
            'total_rules': len(results),
            'passed': sum(1 for r in results if r.status == 'passed'),
            'warning': sum(1 for r in results if r.status == 'warning'),
            'failed': sum(1 for r in results if r.status == 'failed')
        }
        
        return jsonify({
            'message': f'执行完成，共 {len(results)} 个规则',
            'result_summary': result_summary
        }), 201
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()
