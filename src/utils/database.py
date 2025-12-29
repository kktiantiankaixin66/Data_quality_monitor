"""数据库工具模块，提供数据库连接和会话管理功能"""

import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from contextlib import contextmanager

logger = logging.getLogger(__name__)

# 数据库引擎实例
engine = None
# 会话工厂
SessionLocal = None

def init_database(config: dict):
    """初始化数据库连接
    
    Args:
        config: 数据库配置字典，包含host, port, username, password, database等
    """
    global engine, SessionLocal
    
    try:
        # 构建数据库连接URL
        if config.get('driver') == 'mysql':
            db_url = f"mysql+pymysql://{config['username']}:{config['password']}@{config['host']}:{config['port']}/{config['database']}?charset=utf8mb4"
        else:
            # 默认使用MySQL
            db_url = f"mysql+pymysql://{config['username']}:{config['password']}@{config['host']}:{config['port']}/{config['database']}?charset=utf8mb4"
        
        # 创建数据库引擎
        engine = create_engine(db_url, pool_size=10, max_overflow=20)
        
        # 创建会话工厂
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        
        logger.info("数据库连接初始化成功")
        return True
        
    except Exception as e:
        logger.error(f"数据库连接初始化失败: {e}")
        return False

def get_db_session():
    """获取数据库会话
    
    Returns:
        Session: SQLAlchemy会话对象
    """
    if not SessionLocal:
        raise RuntimeError("数据库连接尚未初始化，请先调用init_database函数")
    
    return SessionLocal()

@contextmanager
def db_session():
    """数据库会话上下文管理器
    
    Yields:
        Session: SQLAlchemy会话对象
    """
    session = get_db_session()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
