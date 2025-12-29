"""检查结果管理路由"""

from flask import Blueprint, request, jsonify
import json
from datetime import datetime, timedelta

from src.utils.database import get_db_session
from src.models import CheckResult, QualityRule

# 创建蓝图
bp = Blueprint('check_result', __name__)

@bp.route('/', methods=['GET'])
def get_check_results():
    """获取检查结果列表"""
    session = get_db_session()
    try:
        # 获取查询参数
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        rule_id = request.args.get('rule_id')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        status = request.args.get('status')
        
        # 构建查询
        query = session.query(CheckResult)
        
        if rule_id:
            query = query.filter(CheckResult.rule_id == int(rule_id))
            
        if start_date:
            query = query.filter(CheckResult.checked_at >= datetime.strptime(start_date, '%Y-%m-%d'))
            
        if end_date:
            query = query.filter(CheckResult.checked_at <= datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1))
            
        if status:
            query = query.filter(CheckResult.status == status)
            
        # 分页
        pagination = query.order_by(CheckResult.checked_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
        
        results = []
        for result in pagination.items:
            # 解析详情
            details = json.loads(result.details) if result.details else {}
            
            results.append({
                'id': result.id,
                'rule_id': result.rule_id,
                'status': result.status,
                'total_records': result.total_records,
                'passed_records': result.passed_records,
                'failed_records': result.failed_records,
                'success_rate': result.success_rate,
                'details': details,
                'checked_at': result.checked_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        return jsonify({
            'results': results,
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@bp.route('/<int:id>', methods=['GET'])
def get_check_result(id):
    """获取单个检查结果"""
    session = get_db_session()
    try:
        result = session.query(CheckResult).get(id)
        if not result:
            return jsonify({'error': '检查结果不存在'}), 404
        
        # 获取规则信息
        rule = session.query(QualityRule).get(result.rule_id)
        rule_info = {
            'id': rule.id,
            'name': rule.name,
            'rule_type': rule.rule_type,
            'description': rule.description
        } if rule else None
        
        # 解析详情
        details = json.loads(result.details) if result.details else {}
        
        return jsonify({
            'id': result.id,
            'rule_id': result.rule_id,
            'rule_info': rule_info,
            'status': result.status,
            'total_records': result.total_records,
            'passed_records': result.passed_records,
            'failed_records': result.failed_records,
            'success_rate': result.success_rate,
            'details': details,
            'checked_at': result.checked_at.strftime('%Y-%m-%d %H:%M:%S')
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@bp.route('/rule/<int:rule_id>/history', methods=['GET'])
def get_rule_check_history(rule_id):
    """获取规则的检查历史"""
    session = get_db_session()
    try:
        # 获取查询参数
        days = int(request.args.get('days', 7))
        
        # 计算开始日期
        start_date = datetime.now() - timedelta(days=days)
        
        # 查询历史记录
        results = session.query(CheckResult)
            .filter(CheckResult.rule_id == rule_id)
            .filter(CheckResult.checked_at >= start_date)
            .order_by(CheckResult.checked_at)
            .all()
        
        # 构建结果
        history = []
        for result in results:
            history.append({
                'checked_at': result.checked_at.strftime('%Y-%m-%d %H:%M:%S'),
                'status': result.status,
                'success_rate': result.success_rate,
                'passed_records': result.passed_records,
                'failed_records': result.failed_records
            })
        
        return jsonify({
            'rule_id': rule_id,
            'days': days,
            'history': history
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@bp.route('/summary', methods=['GET'])
def get_check_summary():
    """获取检查结果汇总"""
    session = get_db_session()
    try:
        # 获取查询参数
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # 构建查询
        query = session.query(CheckResult)
        
        if start_date:
            query = query.filter(CheckResult.checked_at >= datetime.strptime(start_date, '%Y-%m-%d'))
            
        if end_date:
            query = query.filter(CheckResult.checked_at <= datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1))
            
        # 获取所有结果
        results = query.all()
        
        # 汇总统计
        total_checks = len(results)
        total_rules = session.query(QualityRule.id).distinct().count()
        
        status_summary = {
            'passed': sum(1 for r in results if r.status == 'passed'),
            'warning': sum(1 for r in results if r.status == 'warning'),
            'failed': sum(1 for r in results if r.status == 'failed')
        }
        
        # 计算平均成功率
        if total_checks > 0:
            avg_success_rate = sum(r.success_rate for r in results) / total_checks
        else:
            avg_success_rate = 0.0
        
        return jsonify({
            'total_checks': total_checks,
            'total_rules': total_rules,
            'status_summary': status_summary,
            'avg_success_rate': round(avg_success_rate, 2)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()
