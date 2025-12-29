"""数据质量监控平台主入口"""

import sys
import os
import logging
from configparser import ConfigParser

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/data_quality.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def load_config(config_path='config/config.ini'):
    """加载配置文件"""
    config = ConfigParser()
    config.read(config_path, encoding='utf-8')
    return config

def main():
    """主函数"""
    logger.info("数据质量监控平台启动")
    
    # 加载配置
    try:
        config = load_config()
        logger.info("配置文件加载成功")
        
        # 打印配置信息
        logger.info(f"数据库配置: {config['database']['host']}:{config['database']['port']}/{config['database']['dbname']}")
        logger.info(f"日志级别: {config['logging']['level']}")
        
    except Exception as e:
        logger.error(f"配置加载失败: {e}")
        return
    
    logger.info("数据质量监控平台初始化完成")

if __name__ == "__main__":
    main()