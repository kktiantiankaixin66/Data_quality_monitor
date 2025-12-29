"""数据源管理路由"""

from flask import Blueprint, request, jsonify

from src.utils.database import get_db_session
from src.models import DataSource

# 创建蓝图
bp = Blueprint('data_source', __name__)

@bp.route('/', methods=['GET'])
def get_data_sources():
    """获取所有数据源"""
    session = get_db_session()
    try:
        data_sources = session.query(DataSource).all()
        result = []
        for ds in data_sources:
            result.append({
                'id': ds.id,
                'name': ds.name,
                'type': ds.type,
                'host': ds.host,
                'port': ds.port,
                'database_name': ds.database_name,
                'username': ds.username,
                'status': ds.status,
                'description': ds.description,
                'created_at': ds.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': ds.updated_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@bp.route('/<int:id>', methods=['GET'])
def get_data_source(id):
    """获取单个数据源"""
    session = get_db_session()
    try:
        ds = session.query(DataSource).get(id)
        if not ds:
            return jsonify({'error': '数据源不存在'}), 404
        
        return jsonify({
            'id': ds.id,
            'name': ds.name,
            'type': ds.type,
            'host': ds.host,
            'port': ds.port,
            'database_name': ds.database_name,
            'username': ds.username,
            'status': ds.status,
            'description': ds.description,
            'created_at': ds.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': ds.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@bp.route('/', methods=['POST'])
def create_data_source():
    """创建数据源"""
    session = get_db_session()
    try:
        data = request.get_json()
        
        ds = DataSource(
            name=data['name'],
            type=data['type'],
            host=data['host'],
            port=data['port'],
            database_name=data['database_name'],
            username=data['username'],
            password=data['password'],
            status=data.get('status', 1),
            description=data.get('description', '')
        )
        
        session.add(ds)
        session.commit()
        
        return jsonify({'id': ds.id, 'message': '数据源创建成功'}), 201
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@bp.route('/<int:id>', methods=['PUT'])
def update_data_source(id):
    """更新数据源"""
    session = get_db_session()
    try:
        ds = session.query(DataSource).get(id)
        if not ds:
            return jsonify({'error': '数据源不存在'}), 404
        
        data = request.get_json()
        
        ds.name = data.get('name', ds.name)
        ds.type = data.get('type', ds.type)
        ds.host = data.get('host', ds.host)
        ds.port = data.get('port', ds.port)
        ds.database_name = data.get('database_name', ds.database_name)
        ds.username = data.get('username', ds.username)
        if 'password' in data and data['password']:
            ds.password = data['password']
        ds.status = data.get('status', ds.status)
        ds.description = data.get('description', ds.description)
        
        session.commit()
        
        return jsonify({'message': '数据源更新成功'})
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@bp.route('/<int:id>', methods=['DELETE'])
def delete_data_source(id):
    """删除数据源"""
    session = get_db_session()
    try:
        ds = session.query(DataSource).get(id)
        if not ds:
            return jsonify({'error': '数据源不存在'}), 404
        
        session.delete(ds)
        session.commit()
        
        return jsonify({'message': '数据源删除成功'})
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()
