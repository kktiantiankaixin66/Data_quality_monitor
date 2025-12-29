"""数据质量监控平台Web后端"""

import os
import sys
import logging
from flask import Flask, jsonify
from flask_cors import CORS

# 添加项目路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from src.utils.database import init_database

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/web_backend.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 创建Flask应用
app = Flask(__name__)

# 启用CORS
CORS(app)

# 加载配置
app.config.from_pyfile('config.py')

# 初始化数据库
if not init_database(app.config['DB_CONFIG']):
    logger.error('数据库初始化失败，无法启动应用')
    sys.exit(1)

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        'status': 'ok',
        'message': '数据质量监控平台后端服务正常运行',
        'timestamp': os.popen('date').read().strip()
    })

# 注册蓝图
from routes import data_source_routes, quality_rule_routes, check_result_routes

app.register_blueprint(data_source_routes.bp, url_prefix='/api/data_sources')
app.register_blueprint(quality_rule_routes.bp, url_prefix='/api/quality_rules')
app.register_blueprint(check_result_routes.bp, url_prefix='/api/check_results')

@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({'error': '资源不存在'}), 404

@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    logger.error(f'服务器内部错误: {str(error)}')
    return jsonify({'error': '服务器内部错误'}), 500

if __name__ == '__main__':
    """启动应用"""
    logger.info('启动数据质量监控平台后端服务...')
    app.run(
        host=app.config.get('HOST', '0.0.0.0'),
        port=app.config.get('PORT', 5000),
        debug=app.config.get('DEBUG', False)
    )

