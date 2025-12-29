"""数据质量监控Airflow DAG"""

import os
import sys
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from airflow.models import Variable

# 添加项目路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from src.engine.quality_engine import QualityEngine
from src.utils.database import get_db_session

# 默认参数
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2023, 1, 1),
    'email': ['admin@example.com'],
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# 创建DAG实例
dag = DAG(
    'data_quality_check',
    default_args=default_args,
    description='数据质量监控任务',
    schedule_interval=timedelta(hours=1),  # 每小时执行一次
    catchup=False,
)

def run_data_quality_check():
    """执行数据质量检查"""
    print("开始执行数据质量检查...")
    
    # 获取数据库会话
    session = get_db_session()
    try:
        # 创建质量引擎实例
        engine = QualityEngine()
        
        # 执行所有规则
        results = engine.execute_all_rules(session)
        
        print(f"数据质量检查完成，共执行 {len(results)} 个规则")
        
        # 统计结果
        passed_count = sum(1 for r in results if r.status == 'passed')
        warning_count = sum(1 for r in results if r.status == 'warning')
        failed_count = sum(1 for r in results if r.status == 'failed')
        
        print(f"检查结果统计: 通过 {passed_count}, 警告 {warning_count}, 失败 {failed_count}")
        
        # 如果有失败的规则，抛出异常以触发告警
        if failed_count > 0:
            raise Exception(f"数据质量检查发现 {failed_count} 个失败规则")
            
    except Exception as e:
        print(f"数据质量检查失败: {e}")
        raise
    finally:
        session.close()

# 创建PythonOperator
task_check_data_quality = PythonOperator(
    task_id='check_data_quality',
    python_callable=run_data_quality_check,
    dag=dag,
)

# 可以在这里添加其他任务，如发送报告、生成汇总等

if __name__ == "__main__":
    # 用于本地测试
    run_data_quality_check()
