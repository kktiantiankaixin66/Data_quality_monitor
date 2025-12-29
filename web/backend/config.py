"""Flask应用配置"""

import os
from configparser import ConfigParser

# 读取配置文件
config = ConfigParser()
config_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../config/config.ini'))
config.read(config_path, encoding='utf-8')

# 应用配置
DEBUG = config.getboolean('app', 'debug', fallback=True)
HOST = config.get('app', 'host', fallback='0.0.0.0')
PORT = config.getint('app', 'port', fallback=5000)
SECRET_KEY = config.get('app', 'secret_key', fallback='your-secret-key')

# 数据库配置
DB_CONFIG = {
    'host': config.get('database', 'host'),
    'port': config.getint('database', 'port'),
    'database': config.get('database', 'database'),
    'username': config.get('database', 'username'),
    'password': config.get('database', 'password')
}

# 日志配置
LOG_LEVEL = config.get('logging', 'level', fallback='INFO')
LOG_FILE = config.get('logging', 'file', fallback='logs/app.log')

# 告警配置
ALERT_EMAIL = config.get('alert', 'email')
SMTP_SERVER = config.get('alert', 'smtp_server')
SMTP_PORT = config.getint('alert', 'smtp_port')
SMTP_USERNAME = config.get('alert', 'smtp_username')
SMTP_PASSWORD = config.get('alert', 'smtp_password')
